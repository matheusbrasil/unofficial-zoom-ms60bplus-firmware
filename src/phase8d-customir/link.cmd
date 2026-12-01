-e ir_gate
--retain=ir_load
--retain=cand_load
--retain=cir_in_chain
--retain=import_stub
stock_gate   = 0xc01d60e4;
stock_zir    = 0xc01dbbe4;
stock_fxload = 0xc01cdbc4;
MEMORY {
  RS : o = 0xc01dcee0, l = 0x20   /* entry packet of the WAV import driver c01dcee0 -> error stub */
  R8 : o = 0xc01dcf00, l = 0x140  /* rest of c01dcee0 (dead after the stub) + dead getter c01dd030 head */
  R9 : o = 0xc01dcda0, l = 0x100  /* WAV converter c01dcd90 (only caller c01dcf8c in the dead import driver); whole packets only */
  R7 : o = 0xc01dd040, l = 0x40   /* dead getter c01dd030 tail + dead user-IR playback loader c01dd048 */
  R6 : o = 0xc02027c0, l = 0x80   /* old USB AUDIO rows helper (caller removed in phase 7) */
}
SECTIONS { .t_stub > RS  .t_8c > R8  .c_tab > R8  .t_ld > R9  .t_cand > R7  .t_chain > R6 }
