fw_value_key     = 0xc021fd74;
fw_value_draw    = 0xc021fe54;
fw_snprintf      = 0xc0236a00;
fw_get_monitor   = 0xc01fc2c4;
fw_store_monitor = 0xc01fc004;
fw_apply_monitor = 0xc0228a00;
fw_get_recgain   = 0xc01fc2ac;
fw_store_recgain = 0xc01fbfec;
fw_apply_recgain = 0xc02289d0;
fw_fmt_d         = 0xc0274e2c;
fw_enter_value   = 0xc021fe44;
--retain="*(.usbdesc)"
--retain="*(.usblist)"
--retain="*(.usbbmp)"
--retain="*(.text)"
--entry_point=key_mon
-heap 0
-stack 0
--retain="*(.usbstr)"
SECTIONS
{
  .text     > 0xc022e620      /* dead: old USB AUDIO item code c022e620-c022e73f (288 bytes)     */
  .usbdesc  > 0xc02037e0      /* dead: old rows engine c02037cc, full fetch packets c02037e0-c02038bf */
  .usblist  > 0xc0203828
  .usbstr   > 0xc0203880
  .usbbmp   > 0xc025d250      /* dead: old item 2/3 pictures c025d250-c025da5f (2064 bytes)      */
}
