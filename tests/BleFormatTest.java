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
        System.out.println("BLE format and standard generic battery checks passed");
    }
}
