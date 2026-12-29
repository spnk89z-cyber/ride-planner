package com.t30.rideplanner;

import android.Manifest;
import android.app.Activity;
import android.app.AlertDialog;
import android.bluetooth.*;
import android.bluetooth.le.*;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Context;
import android.content.pm.PackageManager;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.ViewGroup;
import android.widget.*;
import java.util.*;

/**
 * Explicit, foreground-only BLE diagnostic. No characteristic writes, bond management, firmware,
 * background scanning, cloud traffic or vehicle control commands. Only the exact Raptee
 * notification CCCD can be configured, after explicit parked-user approval.
 */
public final class BleDiagnosticActivity extends Activity {
    private static final int PERMISSIONS = 41, MAX_DEVICES = 50, MAX_ATTRIBUTES = 250;
    private static final long SCAN_MS = 10000, CONNECT_MS = 15000, READ_MS = 7000, SAMPLE_MS = 45000, SAMPLE_GAP_MS = 450, CYCLE_GAP_MS = 3000;
    private static final int BG = 0xff101729, CARD = 0xff172036, INK = 0xffeef2fb, MUT = 0xffa4b1ca;
    private final Handler ui = new Handler(Looper.getMainLooper());
    private final LinkedHashMap<String, Seen> seen = new LinkedHashMap<>();
    private final ArrayList<String> inventory = new ArrayList<>();
    private LinearLayout root, deviceArea, devices, details, samplePanel, sampleRows, sampleReads;
    private TextView sampleState;
    private Button sampleButton,listenButton;
    private TextView listenStatus;
    private BluetoothGattCharacteristic listenTarget;
    private BluetoothGattDescriptor listenDescriptor;
    private int listenState; // 0 idle, 1 enabling, 2 listening, 3 disabling
    private String listenOutcome="not tested";
    private long listenStartedAt,listenElapsedMs;
    private BleFormat.SampleStat notificationStats=new BleFormat.SampleStat();
    private final Runnable listenTimeout=()->{notificationStats.failed(-3);String result=listenState==1?"setup timed out":"cleanup timed out";disconnect();listenOutcome=result;listenStatus.setText("Notifications · "+listenOutcome+" · "+notificationStats.summary());message("Notification setup or cleanup timed out. Reconnect to retry.");};
    private final Runnable listenDeadline=()->stopListening("45-second listening window finished.");
    private TextView status;
    private Button scanButton, disconnectButton, reportButton;
    private BluetoothAdapter adapter;
    private BluetoothLeScanner scanner;
    private ScanCallback scanCallback;
    private BluetoothGatt gatt;
    private BluetoothGattCharacteristic pending;
    private Runnable scanTimeout, connectionTimeout, readTimeout;
    private final ArrayList<BluetoothGattCharacteristic> sampleTargets=new ArrayList<>();
    private final LinkedHashMap<String,BleFormat.SampleStat> sampleStats=new LinkedHashMap<>();
    private final HashSet<String> sampleBlocked=new HashSet<>();
    private boolean sampling, pendingSample;
    private int sampleIndex;
    private long sampleUntil;
    private final Runnable sampleTick=this::nextSample;
    private final Runnable sampleDeadline=()->stopSampling("Sampling finished.");
    private boolean visible;
    private int scanEpoch;
    private static final class Seen {
        final BluetoothDevice device; final String name; final int rssi; final boolean connectable;
        Seen(BluetoothDevice d, String n, int r, boolean c) {device=d;name=n;rssi=r;connectable=c;}
    }
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().setStatusBarColor(0xff0b3d91);
        getWindow().setNavigationBarColor(BG);
        ScrollView scroll = new ScrollView(this); scroll.setFillViewport(true); scroll.setBackgroundColor(BG);
        root = new LinearLayout(this); root.setOrientation(LinearLayout.VERTICAL); root.setPadding(dp(16),dp(14),dp(16),dp(18));
        scroll.addView(root); setContentView(scroll);
        title(root,"Connected vehicle");
        label(root,"Bluetooth diagnostics · parked only",MUT,15);
        label(root,"Park before connecting. Only connect to your own bike dashboard. No vehicle commands, pairing requests, keyfob access or firmware operations. Optional listening configures only the standard notification setting.",MUT,14);
        status=label(root,"Ready to scan",INK,15);
        scanButton=button(root,"Scan nearby devices",()->{if(scanCallback!=null){stopScan();message("Scan stopped.");}else beginScan();});
        disconnectButton=button(root,"Disconnect",()->{disconnect();message("Disconnected.");});
        disconnectButton.setEnabled(false);
        reportButton=button(root,"Copy service report",this::copyReport);
        reportButton.setEnabled(false);
        label(root,"Reports include service IDs, access flags and sample counts only. No device addresses or raw values.",MUT,13);
        samplePanel=column(root);
        section(samplePanel,"Raptee data sampling");
        sampleState=label(samplePanel,"Not connected",MUT,14);
        sampleButton=button(samplePanel,"Start 45-second sample",()->{if(sampling)stopSampling("Sampling stopped.");else startSampling();});
        sampleRows=column(samplePanel);
        listenStatus=label(samplePanel,"Notification listener not available.",MUT,14);
        listenButton=button(samplePanel,"Listen for data · 45 seconds",()->{if(listenState!=0)stopListening("Stopped.");else confirmListen();});
        listenButton.setEnabled(false);
        label(samplePanel,"To inspect an individual value, use Read below. The result opens on screen; the service report never includes raw bytes.",MUT,13);
        sampleReads=column(samplePanel);
        samplePanel.setVisibility(android.view.View.GONE);
        deviceArea=column(root);
        section(deviceArea,"Nearby devices");
        devices=column(deviceArea);
        section(root,"Device services");
        details=column(root);
        label(details,"Select your motorcycle's dashboard after scanning.",MUT,14);
        button(root,"Back to Ride Planner",this::finish);
    }
    @Override protected void onResume(){super.onResume();visible=true;}
    @Override protected void onPause(){
        visible=false;stopScan();if(gatt!=null){disconnect();message("Disconnected when leaving diagnostics.");}else disconnect();super.onPause();
    }
    @Override protected void onDestroy(){stopScan();disconnect();ui.removeCallbacksAndMessages(null);super.onDestroy();}
    private int dp(int n){return Math.round(n*getResources().getDisplayMetrics().density);}
    private LinearLayout column(LinearLayout parent){
        LinearLayout v=new LinearLayout(this);v.setOrientation(LinearLayout.VERTICAL);
        parent.addView(v,new LinearLayout.LayoutParams(-1,-2));return v;
    }
    private TextView label(LinearLayout parent,String value,int color,int size){
        TextView t=new TextView(this);t.setText(value);t.setTextColor(color);t.setTextSize(size);
        t.setPadding(dp(4),dp(7),dp(4),dp(7));parent.addView(t,new LinearLayout.LayoutParams(-1,-2));return t;
    }
    private void title(LinearLayout parent,String value){TextView t=label(parent,value,INK,24);t.setTypeface(null,1);}
    private void section(LinearLayout parent,String value){TextView t=label(parent,value,INK,19);t.setTypeface(null,1);}
    private Button button(LinearLayout parent,String value,Runnable action){
        Button b=new Button(this);b.setAllCaps(false);b.setText(value);b.setTextSize(15);b.setTextColor(INK);
        b.setBackgroundTintList(android.content.res.ColorStateList.valueOf(CARD));
        b.setMinHeight(dp(48));b.setOnClickListener(v->action.run());
        LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT,ViewGroup.LayoutParams.WRAP_CONTENT);
        p.setMargins(0,dp(4),0,dp(4));parent.addView(b,p);return b;
    }
    private void message(String s){if(status!=null)status.setText(s);}
    private boolean allowed(){
        // The existing wrapper targets SDK 29; retain Android's documented legacy
        // Bluetooth + foreground location permission model. No background request.
        if(checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION)!=PackageManager.PERMISSION_GRANTED){
            requestPermissions(new String[]{Manifest.permission.ACCESS_FINE_LOCATION,Manifest.permission.ACCESS_COARSE_LOCATION},PERMISSIONS);
            message("Allow precise location for the Bluetooth scan, then tap Scan again.");return false;
        }
        return true;
    }
    @Override public void onRequestPermissionsResult(int code,String[] permissions,int[] results){
        super.onRequestPermissionsResult(code,permissions,results);
        if(code==PERMISSIONS)message(checkSelfPermission(Manifest.permission.ACCESS_FINE_LOCATION)==PackageManager.PERMISSION_GRANTED
            ?"Permission granted. Tap Scan nearby devices.":"Permission denied. Enable location permission in Android settings to scan.");
    }
    private void beginScan(){
        if(!visible||!allowed())return;
        try {
            BluetoothManager manager=(BluetoothManager)getSystemService(Context.BLUETOOTH_SERVICE);
            adapter=manager==null?null:manager.getAdapter();
            if(adapter==null||!getPackageManager().hasSystemFeature(PackageManager.FEATURE_BLUETOOTH_LE)){message("This phone does not support BLE.");return;}
            if(!adapter.isEnabled()){message("Turn on Bluetooth in Android settings, then scan again.");return;}
            disconnect();clearSamples();deviceArea.setVisibility(android.view.View.VISIBLE);seen.clear();devices.removeAllViews();details.removeAllViews();inventory.clear();reportButton.setEnabled(false);
            label(details,"Choose only your own motorcycle dashboard.",MUT,14);
            scanner=adapter.getBluetoothLeScanner();if(scanner==null){message("Bluetooth scanner unavailable.");return;}
            final int epoch=++scanEpoch;
            scanCallback=new ScanCallback(){
                @Override public void onScanResult(int type,ScanResult result){ui.post(()->record(epoch,result));}
                @Override public void onBatchScanResults(List<ScanResult> results){ui.post(()->{for(ScanResult r:results)record(epoch,r);});}
                @Override public void onScanFailed(int error){ui.post(()->{if(epoch==scanEpoch){stopScan();message("Scan could not start ("+error+"). Check Bluetooth and location settings.");}});}
            };
            scanner.startScan(Collections.emptyList(),new ScanSettings.Builder().setScanMode(ScanSettings.SCAN_MODE_BALANCED).build(),scanCallback);
            scanButton.setText("Stop scan");message("Scanning for 10 seconds…");
            scanTimeout=()->{stopScan();message(seen.isEmpty()?"No BLE devices found. Check bike power, Bluetooth and phone location settings.":"Scan complete. "+seen.size()+" devices found.");};
            ui.postDelayed(scanTimeout,SCAN_MS);
        }catch(SecurityException e){stopScan();message("Bluetooth or location permission unavailable. Check Android settings.");}
         catch(RuntimeException e){stopScan();message("Bluetooth scan unavailable. Try again.");}
    }
    private void record(int epoch,ScanResult r){
        if(!visible||scanCallback==null||epoch!=scanEpoch||r==null)return;
        try {
            BluetoothDevice d=r.getDevice();if(d==null)return;String id=d.getAddress();
            String n=r.getScanRecord()==null?null:r.getScanRecord().getDeviceName();
            if(n==null||n.trim().isEmpty())n=d.getName();
            n=clean(n,60);if(n.isEmpty())n="Unnamed device";
            boolean canConnect=Build.VERSION.SDK_INT<26||r.isConnectable();
            if(!seen.containsKey(id)&&seen.size()>=MAX_DEVICES)return;
            Seen previous=seen.put(id,new Seen(d,n,r.getRssi(),canConnect));
            if(previous==null||Math.abs(previous.rssi-r.getRssi())>=5||!previous.name.equals(n))renderDevices();
        }catch(SecurityException ignored){}
    }
    private void renderDevices(){
        devices.removeAllViews();List<Seen> list=new ArrayList<>(seen.values());list.sort((a,b)->Integer.compare(b.rssi,a.rssi));
        for(Seen d:list){
            // Address used only locally to distinguish identically named radios.
            String address=d.device.getAddress();String suffix=address.length()>=5?address.substring(address.length()-5):"";
            Button b=button(devices,d.name+"  ·  "+d.rssi+" dBm"+(suffix.isEmpty()?"":"  ·  "+suffix)+(d.connectable?"":"  ·  non-connectable"),()->confirmConnect(d));
            b.setEnabled(d.connectable);
        }
    }
    private void stopScan(){
        ++scanEpoch;if(scanTimeout!=null){ui.removeCallbacks(scanTimeout);scanTimeout=null;}
        ScanCallback c=scanCallback;scanCallback=null;BluetoothLeScanner s=scanner;scanner=null;
        if(c!=null&&s!=null)try{s.stopScan(c);}catch(RuntimeException ignored){}
        if(scanButton!=null)scanButton.setText("Scan nearby devices");
    }
    private void confirmConnect(Seen d){
        stopScan();new AlertDialog.Builder(this).setTitle("Is this your motorcycle dashboard?")
            .setMessage("Connect to "+d.name+" only if you recognize it as your own parked bike. Do not select the remote key, a lock, or other devices. A secured service may be unavailable; cancel any unexpected pairing prompt.")
            .setNegativeButton("Cancel",null).setPositiveButton("Connect read-only",(dialog,which)->connect(d)).show();
    }
    private void connect(Seen d){
        if(!visible||!allowed())return;disconnect();clearSamples();inventory.clear();reportButton.setEnabled(false);
        details.removeAllViews();label(details,"Connecting…",MUT,14);message("Connecting to "+d.name+"…");
        try {
            gatt=d.device.connectGatt(this,false,callbacks,BluetoothDevice.TRANSPORT_LE);
            if(gatt==null){message("Connection not available.");return;}
            disconnectButton.setEnabled(true);
            final BluetoothGatt connection=gatt;
            connectionTimeout=()->{if(gatt==connection){disconnect();message("Connection or service discovery timed out.");}};
            ui.postDelayed(connectionTimeout,CONNECT_MS);
        }catch(RuntimeException e){disconnect();message("Could not connect. Bike may not expose BLE services.");}
    }
    private final BluetoothGattCallback callbacks=new BluetoothGattCallback(){
        @Override public void onConnectionStateChange(BluetoothGatt g,int code,int state){ui.post(()->{
            if(!visible||gatt!=g)return;if(code!=BluetoothGatt.GATT_SUCCESS||state==BluetoothProfile.STATE_DISCONNECTED){disconnect();message("Disconnected or connection failed ("+code+").");return;}
            if(state==BluetoothProfile.STATE_CONNECTED)try{message("Connected. Discovering services…");if(!g.discoverServices()){disconnect();message("Service discovery could not start.");}}catch(RuntimeException e){disconnect();message("Service discovery unavailable.");}
        });}
        @Override public void onServicesDiscovered(BluetoothGatt g,int code){ui.post(()->{
            if(!visible||gatt!=g)return;if(connectionTimeout!=null)ui.removeCallbacks(connectionTimeout);connectionTimeout=null;
            if(code!=BluetoothGatt.GATT_SUCCESS){disconnect();message("Service discovery failed ("+code+").");return;}
            renderServices(g);
        });}
        @Override public void onCharacteristicRead(BluetoothGatt g,BluetoothGattCharacteristic c,int code){
            byte[] value=c.getValue();byte[] copy=value==null?null:value.clone();
            ui.post(()->readResult(g,c,copy,code));
        }
        @Override public void onCharacteristicRead(BluetoothGatt g,BluetoothGattCharacteristic c,byte[] value,int code){
            byte[] copy=value==null?null:value.clone();ui.post(()->readResult(g,c,copy,code));
        }
        @Override public void onDescriptorWrite(BluetoothGatt g,BluetoothGattDescriptor d,int code){ui.post(()->descriptorResult(g,d,code));}
        @Override public void onCharacteristicChanged(BluetoothGatt g,BluetoothGattCharacteristic c){
            byte[] value=c.getValue();byte[] copy=value==null?null:value.clone();ui.post(()->notification(g,c,copy));
        }
        @Override public void onCharacteristicChanged(BluetoothGatt g,BluetoothGattCharacteristic c,byte[] value){
            byte[] copy=value==null?null:value.clone();ui.post(()->notification(g,c,copy));
        }
    };
    private void renderServices(BluetoothGatt g){
        inventory.clear();details.removeAllViews();sampleTargets.clear();int count=0;
        for(BluetoothGattService s:g.getServices()){
            if(count>=MAX_ATTRIBUTES)break;
            String su=s.getUuid().toString();section(details,"Service");label(details,su,INK,13);inventory.add("Service "+su);count++;
            for(BluetoothGattCharacteristic ch:s.getCharacteristics()){
                if(count>=MAX_ATTRIBUTES)break;
                final String name=ch.getUuid().toString();final String flags=BleFormat.properties(ch.getProperties());
                label(details,name+"\n"+flags,MUT,13);inventory.add("  "+name+" ["+flags+"]");count++;
                // Only the exact Raptee readable profile is included in automated sampling.
                if(BleFormat.rapteeReadable(su,name,ch.getProperties())&&sampleTargets.size()<5&&!sampleStats.containsKey(name)){
                    sampleTargets.add(ch);sampleStats.put(name,new BleFormat.SampleStat());
                }
                if((ch.getProperties()&BluetoothGattCharacteristic.PROPERTY_READ)!=0){
                    button(details,"Read value",()->read(ch));
                }
            }
        }
        if(count>=MAX_ATTRIBUTES)label(details,"Report limited to "+MAX_ATTRIBUTES+" entries.",MUT,13);
        if(count==0)label(details,"No accessible GATT services found.",MUT,14);
        deviceArea.setVisibility(android.view.View.GONE);
        message("Connected · "+g.getServices().size()+" services · "+sampleTargets.size()+" Raptee sample candidates");
        reportButton.setEnabled(!inventory.isEmpty());
        if(!sampleTargets.isEmpty()){
            samplePanel.setVisibility(android.view.View.VISIBLE);sampleButton.setEnabled(true);
            sampleState.setText("Readable attributes found, but vehicle telemetry is not verified. Sample while parked.");
            sampleReads.removeAllViews();
            sampleTargets.sort((a,b)->b.getUuid().toString().compareTo(a.getUuid().toString()));
            listenTarget=null;listenDescriptor=null;
            for(BluetoothGattCharacteristic c:sampleTargets){
                String id=c.getUuid().toString();
                if(BleFormat.RAPTEE_NOTIFY.equals(id)){
                    BluetoothGattDescriptor d=c.getDescriptor(UUID.fromString(BleFormat.CCCD));
                    if(d!=null&&BleFormat.rapteeNotify(c.getService().getUuid().toString(),id,c.getProperties(),d.getUuid().toString())){
                        listenTarget=c;listenDescriptor=d;
                    }
                }
                button(sampleReads,"Read · "+id.substring(id.length()-6),()->read(c));
            }
            listenButton.setEnabled(listenTarget!=null);
            listenOutcome=listenTarget==null?"not available (CCCD missing)":"not tested";
            listenStatus.setText(listenTarget==null?"Standard notification setting unavailable.":"Optional listener ready; no verified vehicle values yet.");
            renderSampleRows();
        }
    }
    private void clearSamples(){
        stopSampling("Not connected");
        sampleTargets.clear();sampleBlocked.clear();for(BleFormat.SampleStat stats:sampleStats.values())stats.clearRaw();
        sampleStats.clear();notificationStats.clearRaw();notificationStats=new BleFormat.SampleStat();listenTarget=null;listenDescriptor=null;listenOutcome="not tested";listenStartedAt=0;listenElapsedMs=0;
        if(sampleRows!=null)sampleRows.removeAllViews();
        if(sampleReads!=null)sampleReads.removeAllViews();
        if(samplePanel!=null)samplePanel.setVisibility(android.view.View.GONE);
    }
    private void renderSampleRows(){
        if(sampleRows==null)return;sampleRows.removeAllViews();
        for(Map.Entry<String,BleFormat.SampleStat> entry:sampleStats.entrySet()){
            String id=entry.getKey();String suffix=id.substring(id.length()-6);
            label(sampleRows,suffix+" · "+entry.getValue().summary(),MUT,13);
        }
    }
    private void startSampling(){
        if(!visible||gatt==null||sampleTargets.isEmpty()||pending!=null||listenState!=0){message("Reconnect to your bike or wait for the current read.");return;}
        sampleBlocked.clear();sampleIndex=0;sampling=true;sampleUntil=android.os.SystemClock.elapsedRealtime()+SAMPLE_MS;
        sampleButton.setText("Stop sampling");sampleState.setText("Reading five allowlisted attributes only. No write commands.");
        ui.removeCallbacks(sampleTick);ui.removeCallbacks(sampleDeadline);ui.postDelayed(sampleDeadline,SAMPLE_MS);ui.post(sampleTick);
    }
    private void stopSampling(String reason){
        sampling=false;ui.removeCallbacks(sampleTick);ui.removeCallbacks(sampleDeadline);
        if(sampleButton!=null)sampleButton.setText("Start 45-second sample");
        if(sampleState!=null)sampleState.setText(reason+" Vehicle values still need verified decoding.");
        for(BleFormat.SampleStat stats:sampleStats.values())stats.clearRaw();
    }
    private void nextSample(){
        if(!sampling)return;
        if(!visible||gatt==null||android.os.SystemClock.elapsedRealtime()>=sampleUntil){stopSampling("Sampling finished.");return;}
        if(pending!=null){ui.postDelayed(sampleTick,SAMPLE_GAP_MS);return;}
        if(sampleTargets.isEmpty()||sampleBlocked.size()>=sampleTargets.size()){stopSampling("No more readable attributes in this session.");return;}
        int checked=0;
        while(checked++<sampleTargets.size()){
            BluetoothGattCharacteristic c=sampleTargets.get(sampleIndex++%sampleTargets.size());
            if(!sampleBlocked.contains(c.getUuid().toString())){
                if(issueRead(c,true))return;
                sampleBlocked.add(c.getUuid().toString());
                BleFormat.SampleStat stat=statFor(c);if(stat!=null)stat.failed(-2);renderSampleRows();
            }
        }
        stopSampling("No more readable attributes in this session.");
    }
    private void scheduleNext(){
        if(sampling&&!sampleTargets.isEmpty())ui.postDelayed(sampleTick,sampleIndex%sampleTargets.size()==0?CYCLE_GAP_MS:SAMPLE_GAP_MS);
    }
    private BleFormat.SampleStat statFor(BluetoothGattCharacteristic c){
        return BleFormat.rapteeReadable(c.getService().getUuid().toString(),c.getUuid().toString(),c.getProperties())?sampleStats.get(c.getUuid().toString()):null;
    }
    private void read(BluetoothGattCharacteristic c){
        if(!visible||gatt==null){readNotice("Not connected","Connect again to read.");return;}
        if(listenState!=0){readNotice("Listening in progress","Stop listening before reading a single value.");return;}
        if(sampling){readNotice("Sampling in progress","Stop sampling before reading a single value.");return;}
        if(pending!=null){readNotice("Read in progress","Wait for the current read to finish.");return;}
        if(!issueRead(c,false)){
            BleFormat.SampleStat stat=statFor(c);
            if(stat!=null){stat.failed(-2);renderSampleRows();}
            message("Read not available.");readNotice("Read not started","The Bluetooth stack did not accept the read. Reconnect and try once more.");
        }else Toast.makeText(this,"Reading "+c.getUuid().toString().substring(30)+"…",Toast.LENGTH_SHORT).show();
    }
    private void readNotice(String title,String body){
        if(visible&&!isFinishing())new AlertDialog.Builder(this).setTitle(title).setMessage(body).setPositiveButton("Done",null).show();
    }
    private boolean issueRead(BluetoothGattCharacteristic c,boolean sample){
        if(!visible||gatt==null||pending!=null||(c.getProperties()&BluetoothGattCharacteristic.PROPERTY_READ)==0)return false;
        if(sample&&!BleFormat.rapteeReadable(c.getService().getUuid().toString(),c.getUuid().toString(),c.getProperties()))return false;
        try{
            pending=c;pendingSample=sample;
            if(!gatt.readCharacteristic(c)){pending=null;pendingSample=false;return false;}
            if(!sample)message("Reading selected attribute…");
            BluetoothGatt connection=gatt;
            readTimeout=()->{if(gatt==connection&&pending==c){
                boolean manual=!pendingSample;
                BleFormat.SampleStat stat=statFor(c);
                if(stat!=null){stat.failed(-3);renderSampleRows();}
                disconnect();message("Read timed out. Reconnect to continue.");
                if(manual)readNotice("Read timed out","No response within 7 seconds. Reconnect to continue.");
            }};ui.postDelayed(readTimeout,READ_MS);return true;
        }catch(RuntimeException e){pending=null;pendingSample=false;return false;}
    }
    private void readResult(BluetoothGatt g,BluetoothGattCharacteristic c,byte[] value,int code){
        if(!visible||gatt!=g||pending!=c)return;
        boolean wasSample=pendingSample;
        pending=null;pendingSample=false;if(readTimeout!=null)ui.removeCallbacks(readTimeout);readTimeout=null;
        BleFormat.SampleStat stat=statFor(c);
        if(stat!=null){
            if(code==BluetoothGatt.GATT_SUCCESS)stat.received(value);
            else{stat.failed(code);if(wasSample)sampleBlocked.add(c.getUuid().toString());}
            renderSampleRows();
        }
        if(wasSample){
            // Never retry in this session if access is restricted or not permitted.
            if(code==5||code==8||code==15){
                renderSampleRows();stopSampling("Access restricted. No pairing or authorization requested.");return;
            }
            renderSampleRows();
            if(sampling){
                int total=0,empty=0;for(BleFormat.SampleStat st:sampleStats.values()){total+=st.count;empty+=st.empty;}
                sampleState.setText(total+" non-empty · "+empty+" empty responses. No bike readings assumed.");
                scheduleNext();
            }else if(stat!=null)stat.clearRaw();
            return;
        }
        if(stat!=null)stat.clearRaw();
        if(code!=BluetoothGatt.GATT_SUCCESS){message("Read unavailable ("+code+"). Secured data may require manufacturer access.");
            readNotice("Read unavailable","Status "+code+". No access changes attempted.");return;}
        if(value==null){message("Read completed without a payload.");readNotice("No payload returned",c.getUuid()+"\n\nAndroid did not provide a value. No vehicle reading available.");return;}
        if(value.length==0){
            message("Read completed · 0 bytes.");
            String reason=(c.getProperties()&BluetoothGattCharacteristic.PROPERTY_NOTIFY)!=0?" This characteristic supports notifications, but this diagnostic does not subscribe.":"";
            readNotice("Empty response",c.getUuid()+"\n\nRead succeeded, but returned 0 bytes."+reason+" No vehicle reading available.");
            return;
        }
        String text=BleFormat.privateDisplay(c.getService().getUuid().toString(),c.getUuid().toString(),value);
        if(BleFormat.isBattery(c.getService().getUuid().toString(),c.getUuid().toString())){
            int battery=BleFormat.battery(value);
            if(battery>=0)text="Generic BLE battery level: "+battery+"%\nThis may be the dashboard or accessory battery, not your EV traction battery.\n\n"+text;
        }
        message("Read complete. Value displayed locally.");
        new AlertDialog.Builder(this).setTitle("Read-only value").setMessage(c.getUuid()+"\n\n"+text)
            .setPositiveButton("Done",null).show();
    }
    private void confirmListen(){
        if(!visible||gatt==null||listenTarget==null||listenDescriptor==null||sampling||pending!=null){readNotice("Listener unavailable","Connect to your parked Raptee dashboard and stop any current read or sample.");return;}
        new AlertDialog.Builder(this).setTitle("Listen for data while parked?")
            .setMessage("This requests notifications using the standard Bluetooth client configuration descriptor only. It does not write vehicle commands or change vehicle settings. The listener runs for 45 seconds. Cancel unexpected pairing prompts. Raw values are not exported or interpreted.")
            .setNegativeButton("Cancel",null).setPositiveButton("Listen",(dialog,which)->startListening()).show();
    }
    private boolean listenerAllowed(){
        return visible&&gatt!=null&&listenTarget!=null&&listenDescriptor!=null
            &&listenDescriptor.getCharacteristic()==listenTarget
            &&BleFormat.rapteeNotify(listenTarget.getService().getUuid().toString(),listenTarget.getUuid().toString(),listenTarget.getProperties(),listenDescriptor.getUuid().toString());
    }
    // Only the standard CCCD and only enable/disable notification constants can be written.
    private boolean configureListener(boolean enable){
        if(!listenerAllowed())return false;
        try{
            byte[] data=enable?BluetoothGattDescriptor.ENABLE_NOTIFICATION_VALUE:BluetoothGattDescriptor.DISABLE_NOTIFICATION_VALUE;
            if(enable&&!gatt.setCharacteristicNotification(listenTarget,true))return false;
            if(Build.VERSION.SDK_INT>=33)return gatt.writeDescriptor(listenDescriptor,data)==BluetoothStatusCodes.SUCCESS;
            return listenDescriptor.setValue(data)&&gatt.writeDescriptor(listenDescriptor);
        }catch(RuntimeException e){return false;}
    }
    private void startListening(){
        if(!listenerAllowed()||sampling||pending!=null||listenState!=0)return;
        notificationStats.clearRaw();notificationStats=new BleFormat.SampleStat();
        listenState=1;listenOutcome="setup requested";listenStartedAt=0;listenElapsedMs=0;listenButton.setText("Stop listening");sampleButton.setEnabled(false);
        listenStatus.setText("Requesting standard notifications…");
        if(!configureListener(true)){notificationStats.failed(-2);disconnect();listenOutcome="setup unavailable";listenStatus.setText("Notifications · "+listenOutcome);message("Notification request unavailable. No vehicle commands sent.");return;}
        ui.postDelayed(listenTimeout,READ_MS);
    }
    private void descriptorResult(BluetoothGatt g,BluetoothGattDescriptor d,int code){
        if(!visible||gatt!=g||d!=listenDescriptor||(listenState!=1&&listenState!=3))return;
        ui.removeCallbacks(listenTimeout);
        if(code!=BluetoothGatt.GATT_SUCCESS){String result=listenState==1?"setup rejected":"cleanup rejected";notificationStats.failed(code);disconnect();listenOutcome=result+" ("+code+")";listenStatus.setText("Notifications · "+listenOutcome);message("Notification configuration rejected ("+code+"). No retry or pairing attempted.");return;}
        if(listenState==1){
            listenState=2;listenOutcome="listening";listenStartedAt=android.os.SystemClock.elapsedRealtime();listenStatus.setText("Listening · waiting for the bike to send data.");
            ui.postDelayed(listenDeadline,SAMPLE_MS);
        }else{
            try{gatt.setCharacteristicNotification(listenTarget,false);}catch(RuntimeException ignored){}
            listenState=0;listenOutcome="finished; "+listenOutcome;notificationStats.clearRaw();listenButton.setText("Listen for data · 45 seconds");sampleButton.setEnabled(true);
            listenStatus.setText("Listening finished · "+(listenElapsedMs/1000)+" s · "+notificationStats.summary());
        }
    }
    private void stopListening(String reason){
        ui.removeCallbacks(listenDeadline);
        if(listenState==0)return;
        if(listenState==3)return;
        if(listenState==1){disconnect();listenOutcome="cancelled during setup";listenStatus.setText("Notifications · "+listenOutcome);message("Stopped before notification setup completed.");return;}
        listenElapsedMs=listenStartedAt==0?0:Math.max(0,android.os.SystemClock.elapsedRealtime()-listenStartedAt);listenStartedAt=0;
        listenState=3;listenOutcome=reason;listenStatus.setText(reason+" Turning off notifications…");
        if(!configureListener(false)){notificationStats.failed(-2);disconnect();listenOutcome="cleanup unavailable";listenStatus.setText("Notifications · "+listenOutcome);message("Disconnected after notification cleanup failed.");return;}
        ui.postDelayed(listenTimeout,READ_MS);
    }
    private void notification(BluetoothGatt g,BluetoothGattCharacteristic c,byte[] value){
        try{
            if(!visible||gatt!=g||listenState!=2||c!=listenTarget||!listenerAllowed())return;
            notificationStats.received(value);
            listenStatus.setText("Notifications · "+notificationStats.summary()+" · undecoded");
            if(notificationStats.count+notificationStats.empty+notificationStats.errors>=200)stopListening("Sample limit reached.");
        }finally{if(value!=null)Arrays.fill(value,(byte)0);}
    }
    private void disconnect(){
        stopSampling("Disconnected.");
        ui.removeCallbacks(listenTimeout);ui.removeCallbacks(listenDeadline);
        if(gatt!=null&&listenTarget!=null&&listenState!=0)try{gatt.setCharacteristicNotification(listenTarget,false);}catch(RuntimeException ignored){}
        if(listenState!=0){if(listenStartedAt!=0)listenElapsedMs=Math.max(0,android.os.SystemClock.elapsedRealtime()-listenStartedAt);listenOutcome="disconnected before completion";}
        listenStartedAt=0;listenState=0;notificationStats.clearRaw();
        if(listenButton!=null){listenButton.setEnabled(false);listenButton.setText("Listen for data · 45 seconds");}
        if(listenStatus!=null)listenStatus.setText("Disconnected · "+notificationStats.summary());
        if(connectionTimeout!=null)ui.removeCallbacks(connectionTimeout);connectionTimeout=null;
        if(readTimeout!=null)ui.removeCallbacks(readTimeout);readTimeout=null;pending=null;pendingSample=false;
        BluetoothGatt old=gatt;gatt=null;if(old!=null){try{old.disconnect();}catch(RuntimeException ignored){}try{old.close();}catch(RuntimeException ignored){}}
        if(disconnectButton!=null)disconnectButton.setEnabled(false);
        if(sampleButton!=null)sampleButton.setEnabled(false);
        if(deviceArea!=null)deviceArea.setVisibility(android.view.View.VISIBLE);
    }
    private void copyReport(){
        if(inventory.isEmpty())return;
        StringBuilder report=new StringBuilder("Ride Planner BLE service inventory (read-only)\n");
        report.append("No device MAC, credentials or raw characteristic values included. Only sample counts and lengths are shared.\n");
        for(String line:inventory)report.append(line).append('\n');
        if(!sampleStats.isEmpty()){
            report.append("Raptee sample statistics (not decoded telemetry):\n");
            for(Map.Entry<String,BleFormat.SampleStat> entry:sampleStats.entrySet())report.append(entry.getKey()).append(" ").append(entry.getValue().summary()).append('\n');
        }
        if(!sampleStats.isEmpty()){
            long elapsed=listenStartedAt==0?listenElapsedMs:Math.max(0,android.os.SystemClock.elapsedRealtime()-listenStartedAt);
            report.append("Raptee notification test (not decoded telemetry): ").append(listenOutcome).append(" · ").append(elapsed/1000).append(" s · ").append(notificationStats.summary()).append('\n');
        }
        ClipboardManager clipboard=(ClipboardManager)getSystemService(Context.CLIPBOARD_SERVICE);
        if(clipboard!=null){clipboard.setPrimaryClip(ClipData.newPlainText("BLE service inventory",report.toString()));message("Report copied. Paste it into your private support chat.");}
    }
    private static String clean(String text,int max){
        if(text==null)return "";String cleaned=text.replaceAll("[\\p{Cntrl}\\p{Cf}]"," ").trim();return cleaned.substring(0,Math.min(max,cleaned.length()));
    }
}
