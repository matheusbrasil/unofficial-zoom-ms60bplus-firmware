; cir_in_chain(A4 = skip: -1 = none, -2 = the slot being changed, C01AD9D8) -> A4 = 1 if a chain slot j < n
; (n = u16 at C0295CBA, clamped to 6), j != skip, holds a CUSTOMIR id (0x0900A002..4; slot ids at C029587C + 84*j).
; Clobbers only A0, A4, A6-A8, B1, B2, B4-B6, B8, B9 (cab_flag keeps its return address in A1; cand_load keeps
; A2, A3, B7).
        .global cir_in_chain
        .sect   ".t_chain"
cir_in_chain:
        MVK.S1      0x587c,A6
||      MVK.S2      0x5cba,B4
||      CMPEQ.L1    -2,A4,A0            ; A0 = skip the slot being changed
||      MV.L2X      A4,B9               ; B9 = skip
        MVKH.S1     0xc0290000,A6       ; A6 = &slot id[0]
||      MVKH.S2     0xc0290000,B4       ; B4 = &n
        LDHU.D2T2   *B4,B6              ; B6 = n
||      MVK.S2      -9768,B5            ; 0xD9D8
        MVKH.S2     0xc01a0000,B5       ; B5 = &slot being changed (0xC01AD9D8)
        LDW.D2T2    *B5,B4
||      MVK.S1      -24574,A7           ; 0xA002
        MVKH.S1     0x09000000,A7       ; A7 = 0x0900A002
||      ZERO.L1     A4                  ; result
||      ZERO.L2     B8                  ; j
        NOP
        CMPLTU.L2   6,B6,B1             ; n > 6 ?
 [B1]   MVK.L2      6,B6
 [A0]   MV.L2       B4,B9
loop:
        CMPLTU.L2   B8,B6,B1            ; j < n
||      LDW.D1T1    *A6++[21],A8        ; id[j], next slot (84 bytes)
 [!B1]  B.S2        B3                  ; done
||      CMPEQ.L2    B8,B9,B2            ; j == skip
        ADD.L2      1,B8,B8
        NOP         2
        SUB.L1      A8,A7,A8
        CMPLTU.L1   2,A8,A8             ; 1 = not a CUSTOMIR
        OR.L1X      A8,B2,A0            ; ... or the skipped slot
 [!A0]  MVK.L1      1,A4
||      BNOP.S1     loop,5
