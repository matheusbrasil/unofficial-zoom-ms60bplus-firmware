T_TRIM = 0xc0294520;
T_OUT  = 0xc021e894;
T_MIX  = 0xc021e9f4;
T_IN   = 0xc021e880;
--entry_point=usb_hook
--retain=".site"
SECTIONS
{
  .stub > 0xc01dc6a0
  .site > 0xc0294358
}
