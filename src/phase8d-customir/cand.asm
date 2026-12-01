; cand_load(id in A4) -> float load in A4, replacing CALLP c01cdbc4 at c01c3d18 (library type-change budget check).
; Returns about 1000.0 (above the 270 budget, so the stock check refuses the candidate) when the candidate is a
; CUSTOMIR (0x0900A002..4) and cir_in_chain(-2) finds a CUSTOMIR in another slot than the one being changed;
; otherwise tail-calls the stock lookup c01cdbc4 with the original id and return address.
; cir_in_chain (scan.asm) leaves A1-A3 and B7 alone: id in A3, return address in B7, not-a-CUSTOMIR flag in A2.
        .global cand_load
        .global cir_in_chain
        .global stock_fxload
        .sect   ".t_cand"
cand_load:
        MVK.S2      -24574,B0           ; 0xA002
||      MV.L1       A4,A3
||      MV.L2       B3,B7
||      MVK.S1      -2,A4               ; scan mode: skip the slot being changed
        MVKH.S2     0x09000000,B0       ; B0 = 0x0900A002
        SUB.L1X     A3,B0,A2
        CMPLTU.L1   2,A2,A2             ; A2 = 1 if not a CUSTOMIR
        CALLP.S2    cir_in_chain,B3
        MV.L1       A4,A1
||      MV.S1       A3,A4
||      MV.L2       B7,B3
 [A2]   ZERO.L1     A1
 [!A1]  B.S1        stock_fxload
 [A1]   B.S2        B3
 [A1]   MVKH.S1     0x447a0000,A4       ; ~1000.0f
        NOP         4
