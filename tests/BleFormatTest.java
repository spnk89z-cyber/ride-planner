package com.t30.rideplanner;
public final class BleFormatTest {
    public static void main(String[] args){
        if(!BleFormat.properties(2|16).equals("read notify"))throw new AssertionError();
        if(!BleFormat.properties(8).equals("write"))throw new AssertionError();
        if(!BleFormat.hex(new byte[]{0,127,(byte)255}).equals("00 7F FF"))throw new AssertionError();
        if(!BleFormat.hex(new byte[100]).endsWith("(100 bytes)"))throw new AssertionError();
        if(BleFormat.battery(new byte[]{72})!=72 || BleFormat.battery(new byte[]{(byte)255})!=-1 || BleFormat.battery(new byte[]{1,2})!=-1)throw new AssertionError();
        if(!BleFormat.isBattery("0000180f-0000-1000-8000-00805f9b34fb","00002a19-0000-1000-8000-00805f9b34fb"))throw new AssertionError();
        if(BleFormat.isBattery("unknown","00002a19-0000-1000-8000-00805f9b34fb"))throw new AssertionError();
        String svc=BleFormat.RAPTEE_SERVICE, prefix="5261a470-7465-4e48-b56f-72617010000";
        for(int i=1;i<=5;i++)if(!BleFormat.rapteeReadable(svc,prefix+i,2))throw new AssertionError("allowlist");
        if(!BleFormat.rapteeReadable(svc.toUpperCase(),prefix+"5",2|16))throw new AssertionError("read/notify");
        for(int flags:new int[]{0,4,8,16,2|4,2|8,2|64})if(BleFormat.rapteeReadable(svc,prefix+"5",flags))throw new AssertionError("unsafe flags");
        if(BleFormat.rapteeReadable(svc,prefix+"6",2)||BleFormat.rapteeReadable("5261a470-7465-4e48-b56f-726170300000",prefix+"5",2)||BleFormat.rapteeReadable(svc,null,2))throw new AssertionError("unsafe UUID");
        if(!BleFormat.rapteeNotify(svc,prefix+"5",2|16,BleFormat.CCCD))throw new AssertionError("specific notify CCCD");
        if(BleFormat.rapteeNotify(svc,prefix+"4",2|16,BleFormat.CCCD)||BleFormat.rapteeNotify(svc,prefix+"5",2,BleFormat.CCCD)
                ||BleFormat.rapteeNotify(svc,prefix+"5",2|16|8,BleFormat.CCCD)||BleFormat.rapteeNotify(svc,prefix+"5",2|16,"other")
                ||BleFormat.rapteeNotify("other",prefix+"5",2|16,BleFormat.CCCD))throw new AssertionError("notification target restrictions");
        if(!BleFormat.privateDisplay(svc,prefix+"1","RAPTEE".getBytes()).equals("Manufacturer: RAPTEE"))throw new AssertionError("manufacturer");
        if(!BleFormat.privateDisplay(svc,prefix+"2","T30 2026".getBytes()).equals("Model: T30 2026"))throw new AssertionError("model");
        if(!BleFormat.privateDisplay(svc,prefix+"3","TEST-PRIVATE-ID".getBytes()).contains("hidden for privacy"))throw new AssertionError("identity privacy");
        if(BleFormat.privateDisplay(svc,prefix+"3","TEST-PRIVATE-ID".getBytes()).contains("TEST-PRIVATE-ID"))throw new AssertionError("identity not masked");
        BleFormat.SampleStat stat=new BleFormat.SampleStat();
        stat.received(null);stat.received(new byte[0]);stat.received(new byte[]{1,2});stat.received(new byte[]{1,2});stat.received(new byte[]{1,3});
        if(stat.count!=3||stat.errors!=1||stat.empty!=1||stat.changes!=1||stat.lastLength!=2)throw new AssertionError("stats");
        stat.failed(5);stat.clearRaw();stat.received(new byte[]{8});if(stat.changes!=1||stat.lastError!=5)throw new AssertionError("clear/failure");
        stat.received(new byte[513]);if(stat.lastLength!=513||stat.changes!=2)throw new AssertionError("bounded compare");
        stat.received(new byte[0]);if(stat.empty!=2||stat.lastLength!=0||stat.errors!=2)throw new AssertionError("empty is not a transport failure");
        stat.clearRaw();
        System.out.println("BLE format, generic battery, Raptee read-only allowlist and sample checks passed");
    }
}
