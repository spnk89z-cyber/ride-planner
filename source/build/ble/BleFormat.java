package com.t30.rideplanner;

import java.util.Locale;

/** Pure helpers for displaying untrusted, bounded diagnostics. */
final class BleFormat {
    static String properties(int flags) {
        StringBuilder out=new StringBuilder();
        if((flags&2)!=0)out.append("read ");
        if((flags&4)!=0)out.append("write-without-response ");
        if((flags&8)!=0)out.append("write ");
        if((flags&16)!=0)out.append("notify ");
        if((flags&32)!=0)out.append("indicate ");
        return out.length()==0?"other / unavailable":out.toString().trim();
    }
    static String hex(byte[] value){
        if(value==null||value.length==0)return "(empty)";
        StringBuilder out=new StringBuilder();
        for(int i=0;i<Math.min(value.length,64);i++){
            if(i>0)out.append(' ');
            out.append(String.format(Locale.ROOT,"%02X",value[i]&255));
        }
        if(value.length>64)out.append(" … (").append(value.length).append(" bytes)");
        return out.toString();
    }
    static boolean isBattery(String service,String characteristic){
        return "0000180f-0000-1000-8000-00805f9b34fb".equalsIgnoreCase(service)
            &&"00002a19-0000-1000-8000-00805f9b34fb".equalsIgnoreCase(characteristic);
    }
    static int battery(byte[] data){
        if(data==null||data.length!=1)return -1;
        int percent=data[0]&255;return percent<=100?percent:-1;
    }
}
