; Entry of the on-pedal WAV import driver c01dcee0 (SysEx 64 27 -> c01c1ca8, its only caller): now returns -1,
; the driver's own error code (status 0E to the host). The MS-60B+ never offered user IRs; its body and helpers
; (c01dcd90 convert, c01dc838 parse, c01dc608 read, c01dc4a0 name) become dead and c01dcf00.. holds phase-8c code.
        .global import_stub
        .sect   ".t_stub"
import_stub:
        BNOP.S2     B3,4
        MVK.L1      -1,A4
        NOP
