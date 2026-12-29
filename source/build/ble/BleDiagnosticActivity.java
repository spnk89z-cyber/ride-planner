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
import android.graphics.Color;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.ViewGroup;
import android.widget.*;
import java.util.*;

/**
 * Explicit, foreground-only BLE diagnostic. No writes, bond management, firmware,
 * background scanning, cloud traffic or vehicle control commands.
 */
public final class BleDiagnosticActivity extends Activity {
    private static final int PERMISSIONS = 41, MAX_DEVICES = 50, MAX_ATTRIBUTES = 250;
    private static final long SCAN_MS = 10000, CONNECT_MS = 15000, READ_MS = 7000;
    private static final int BG = 0xff101729, CARD = 0xff172036, INK = 0xffeef2fb, MUT = 0xffa4b1ca;
    private final Handler ui = new Handler(Looper.getMainLooper());
    private final LinkedHashMap<String, Seen> seen = new LinkedHashMap<>();
    private final ArrayList<String> inventory = new ArrayList<>();
    private LinearLayout root, devices, details;
    private TextView status;
    private Button scanButton, disconnectButton, reportButton;
    private BluetoothAdapter adapter;
    private BluetoothLeScanner scanner;
    private ScanCallback scanCallback;
    private BluetoothGatt gatt;
    private BluetoothGattCharacteristic pending;
    private Runnable scanTimeout, connectionTimeout, readTimeout;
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
        label(root,"Scan for your own bike's dashboard. This tool only discovers services and reads selected data. It never unlocks, starts, initiates pairing, writes to or updates the bike. Do not connect to a keyfob, lock or an unidentified device.",MUT,14);
        status=label(root,"Ready to scan",INK,15);
        scanButton=button(root,"Scan nearby devices",()->{if(scanCallback!=null){stopScan();message("Scan stopped.");}else beginScan();});
        disconnectButton=button(root,"Disconnect",()->{disconnect();message("Disconnected.");});
        disconnectButton.setEnabled(false);
        section(root,"Nearby devices");
        devices=column(root);
        section(root,"Device services");
        details=column(root);
        label(details,"Select your motorcycle's dashboard after scanning.",MUT,14);
        reportButton=button(root,"Copy service report",this::copyReport);
        reportButton.setEnabled(false);
        label(root,"Only service and characteristic IDs and access flags are copied. Device addresses and raw values are excluded. Nothing is uploaded.",MUT,13);
        button(root,"Back to Ride Planner",this::finish);
    }
    @Override protected void onResume(){super.onResume();visible=true;}
    @Override protected void onPause(){
        visible=false;stopScan();disconnect();super.onPause();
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
            disconnect();seen.clear();devices.removeAllViews();details.removeAllViews();inventory.clear();reportButton.setEnabled(false);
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
        if(!visible||!allowed())return;disconnect();inventory.clear();reportButton.setEnabled(false);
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
    };
    private void renderServices(BluetoothGatt g){
        inventory.clear();details.removeAllViews();int count=0;
        for(BluetoothGattService s:g.getServices()){
            if(count>=MAX_ATTRIBUTES)break;
            String su=s.getUuid().toString();section(details,"Service");label(details,su,INK,13);inventory.add("Service "+su);count++;
            for(BluetoothGattCharacteristic ch:s.getCharacteristics()){
                if(count>=MAX_ATTRIBUTES)break;
                final String name=ch.getUuid().toString();final String flags=BleFormat.properties(ch.getProperties());
                label(details,name+"\n"+flags,MUT,13);inventory.add("  "+name+" ["+flags+"]");count++;
                if((ch.getProperties()&BluetoothGattCharacteristic.PROPERTY_READ)!=0){
                    button(details,"Read value",()->read(ch));
                }
            }
        }
        if(count>=MAX_ATTRIBUTES)label(details,"Report limited to "+MAX_ATTRIBUTES+" entries.",MUT,13);
        if(count==0)label(details,"No accessible GATT services found.",MUT,14);
        message("Connected · "+g.getServices().size()+" services discovered.");reportButton.setEnabled(!inventory.isEmpty());
    }
    private void read(BluetoothGattCharacteristic c){
        if(!visible||gatt==null){message("Connect again to read.");return;}
        if(pending!=null){message("Wait for the current read to finish.");return;}
        if((c.getProperties()&BluetoothGattCharacteristic.PROPERTY_READ)==0)return;
        try{
            pending=c;if(!gatt.readCharacteristic(c)){pending=null;message("Read not available.");return;}
            message("Reading selected attribute…");BluetoothGatt connection=gatt;
            readTimeout=()->{if(gatt==connection&&pending==c){disconnect();message("Read timed out. Reconnect to continue.");}};ui.postDelayed(readTimeout,READ_MS);
        }catch(RuntimeException e){pending=null;message("Read unavailable.");}
    }
    private void readResult(BluetoothGatt g,BluetoothGattCharacteristic c,byte[] value,int code){
        if(!visible||gatt!=g||pending!=c)return;
        pending=null;if(readTimeout!=null)ui.removeCallbacks(readTimeout);readTimeout=null;
        if(code!=BluetoothGatt.GATT_SUCCESS){message("Read unavailable ("+code+"). Secured data may require manufacturer access.");return;}
        String text=BleFormat.hex(value);
        if(BleFormat.isBattery(c.getService().getUuid().toString(),c.getUuid().toString())){
            int battery=BleFormat.battery(value);
            if(battery>=0)text="Generic BLE battery level: "+battery+"%\nThis may be the dashboard or accessory battery, not your EV traction battery.\n\n"+text;
        }
        message("Read complete. Value displayed locally.");
        new AlertDialog.Builder(this).setTitle("Read-only value").setMessage(c.getUuid()+"\n\n"+text)
            .setPositiveButton("Done",null).show();
    }
    private void disconnect(){
        if(connectionTimeout!=null)ui.removeCallbacks(connectionTimeout);connectionTimeout=null;
        if(readTimeout!=null)ui.removeCallbacks(readTimeout);readTimeout=null;pending=null;
        BluetoothGatt old=gatt;gatt=null;if(old!=null){try{old.disconnect();}catch(RuntimeException ignored){}try{old.close();}catch(RuntimeException ignored){}}
        if(disconnectButton!=null)disconnectButton.setEnabled(false);
    }
    private void copyReport(){
        if(inventory.isEmpty())return;
        StringBuilder report=new StringBuilder("Ride Planner BLE service inventory (read-only)\n");
        report.append("No device MAC, credentials or raw characteristic values included.\n");
        for(String line:inventory)report.append(line).append('\n');
        ClipboardManager clipboard=(ClipboardManager)getSystemService(Context.CLIPBOARD_SERVICE);
        if(clipboard!=null){clipboard.setPrimaryClip(ClipData.newPlainText("BLE service inventory",report.toString()));message("Report copied. Paste it into your private support chat.");}
    }
    private static String clean(String text,int max){
        if(text==null)return "";String cleaned=text.replaceAll("[\\p{Cntrl}\\p{Cf}]"," ").trim();return cleaned.substring(0,Math.min(max,cleaned.length()));
    }
}
