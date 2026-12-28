package com.t30.rideplanner;

import java.util.Locale;
import java.util.Arrays;

/** Pure helpers for displaying untrusted, bounded diagnostics. */
final class BleFormat {

    // The owner's service inventory confirms these are read-only or read/notify.
    // Unknown meanings: never infer speed, SOC, range, or odometer from these bytes.
    static final String RAPTEE_SERVICE="5261a470-7465-4e48-b56f-726170100000";
    static boolean rapteeReadable(String service,String characteristic,int flags){
        if(!RAPTEE_SERVICE.equalsIgnoreCase(service)||characteristic==null)return false;
        if((flags&2)==0||(flags&(4|8|64))!=0)return false;
        for(int i=1;i<=5;i++)if(("5261a470-7465-4e48-b56f-72617010000"+i).equalsIgnoreCase(characteristic))return true;
        return false;
    }
    // Bounded in-memory comparison; no raw data or digest is exported.
    static final class SampleStat {
        private byte[] previous;
        int count,empty,changes,lastLength=-1,errors;
        int lastError=-1;
        void received(byte[] value){
            if(value==null){failed(-1);return;}
            if(value.length==0){empty++;clearRaw();lastLength=0;return;}
            byte[] bounded=Arrays.copyOf(value,Math.min(value.length,512));
            if(previous!=null&&(lastLength!=value.length||!Arrays.equals(previous,bounded)))changes++;
            if(previous!=null)Arrays.fill(previous,(byte)0);
            previous=bounded;lastLength=value.length;
            count++;
        }
        void failed(int error){errors++;lastError=error;}
        void clearRaw(){if(previous!=null){Arrays.fill(previous,(byte)0);previous=null;}}
        String summary(){return count+" non-empty · "+empty+" empty · "+changes+" changes · "+(lastLength<0?"length unknown":lastLength+" bytes (last)")+(errors==0?"":" · "+errors+" failed (last code "+lastError+")");}
    }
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
