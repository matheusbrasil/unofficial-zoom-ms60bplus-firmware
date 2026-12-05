fw_led         = 0xc022e780;
fw_value_key   = 0xc021fd74;
fw_value_draw  = 0xc021fe54;
fw_enter_value = 0xc021fe44;
fw_case_end    = 0xc0203214;   /* epilogue of the item switch c0203108 */
--entry_point=led_color
--retain="*(.text)"
--retain="*(.leddesc)"
--retain="*(.ledlist)"
--retain="*(.ledbmp)"
--retain="*(.ledcase)"
-heap 0
-stack 0
MEMORY {
  /* dead since phase 8D: helpers of the removed WAV import driver c01dcee0 (their only callers were it and its
     converter c01dcd90); whole fetch packets only, see notes/backlight_color.md section 3 */
  R10 : o = 0xc01dc4a0, l = 0x1e0  /* c01dc4a0 IR_INFO writer, c01dc558, c01dc608 SOURCE.WAV reader */
  R11 : o = 0xc01dc720, l = 0x660  /* c01dc720, c01dc7f8, c01dc824, c01dc838 WAV parser, c01dcb28 */
}
SECTIONS {
  .text     > R10
  .ledcase  > R10
  .const    > R10
  .leddesc  > R10
  .ledlist  > R11
  .ledbmp   > R11
}
