; USB-audio hook for MS-60B+ firmware 1.20 (placed over dead code at C01DC6A0, inside the uncalled
; user-IR loader C01DC698). Runs the original -3.8 dB trim, then the dormant USB stages in the
; MS-80IR+ order: OUT read, mix, IN write. All three set up their own arguments.
        .sect ".stub"
        .global usb_hook
        .ref    T_TRIM, T_OUT, T_MIX, T_IN
usb_hook:
        STW     .D2T2   B3,*B15--[2]
        CALLP   .S2     T_TRIM,B3
        CALLP   .S2     T_OUT,B3
        CALLP   .S2     T_MIX,B3
        CALLP   .S2     T_IN,B3
        LDW     .D2T2   *++B15[2],B3
        NOP             4
        BNOP    .S2     B3,5

        .sect ".site"
        .global call_site
call_site:
        CALLP   .S2     usb_hook,B3
