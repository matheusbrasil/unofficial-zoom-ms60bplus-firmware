/* Phase 8d: CUSTOMIR (ids 0x0900A002..4, SFX group 09, INFO class 0x80) support in the chain set-up FUN_c01f89d4.
 * ir_gate  replaces CALLP c01d60e4 at c01f8a00: the per-slot gate before the .ZIR load and the descriptor hook.
 *          Stock c01d60e4(k) is true only for slots whose effect group (C019FB68[k]) equals B14[32] = 5 (BASS AMP),
 *          minus special effects; CUSTOMIR lives in SFX, so it passes here explicitly.
 * ir_load  replaces CALLP c01dbbe4 at c01f8a2c (inst = slot instance, ctx): while a CUSTOMIR is in the chain, an
 *          amp slot gets a neutral cabinet (3 x 512 floats, one impulse at the end of each block, the layout
 *          c01dbbe4 writes when the file is absent) instead of its .ZIR; the amp's Fx_UpdateIR then remixes it.
 *          8d: the impulse height is 1/g, g = the amp's own cabinet-path gain (its _Fx_DynIR_Coe[1], copied to
 *          DynIR state word 1 and multiplied onto the cabinet output: -4.5 .. -24 dB). With 1.0 (8c) the cabinet
 *          path was g quieter than the dry path, so the amp's Cabinet knob changed the level; with 1/g both paths
 *          match and the knob does nothing. Unknown ids get 1.0. CUSTOMIR slots and chains without one load as stock.
 * Amp ids 0x050000n0, n = 1..11: B15N SVT AG750 SWR400 EBH360 MINIMARK TE400 B-MAN100 AC370 SUNN MONOTONE. */
extern int  stock_gate(int k);                  /* c01d60e4 */
extern void stock_zir(int *inst, void *ctx);    /* c01dbbe4 */
extern int  cir_in_chain(int skip);             /* scan.asm, c02027c0 */

#pragma CODE_SECTION(ir_gate, ".t_8c")
#pragma CODE_SECTION(ir_load, ".t_ld")
#pragma DATA_SECTION(cab_inv, ".c_tab")
#define SLOT_ID(k)  (*(volatile unsigned *)(0xC029587Cu + 84u * (unsigned)(k)))
#define IS_CIR(id)  ((unsigned)(id) - 0x0900A002u <= 2u)

/* 1/g, g = _Fx_DynIR_Coe[1] of each amp ZD2 (exact float reciprocals) */
const float cab_inv[12] = {
    1.0f,
    15.8489323f, 14.9623566f, 1.67880404f, 6.30957365f, 5.62341309f, 3.75837398f,
    3.54813385f, 7.9432826f, 3.98107171f, 3.54813385f, 9.44060898f,
};

int ir_gate(int k)
{
    if ((unsigned)k < 6 && IS_CIR(SLOT_ID(k))) return 1;
    return stock_gate(k);
}

void ir_load(int *inst, void *ctx)
{
    unsigned k = (unsigned)inst[0];
    unsigned id, n;
    float a;
    if (k < 6 && !IS_CIR(id = SLOT_ID(k)) && cir_in_chain(-1)) {
        float *b = (float *)inst[5];
        int i;
        n = (id >> 4) & 15u;
        a = ((id & 0xFFFFFF0Fu) == 0x05000000u && n - 1u <= 10u) ? cab_inv[n] : 1.0f;
        #pragma UNROLL(1)
        for (i = 0; i < 1536; i++) b[i] = 0.0f;
        b[511] = a; b[1023] = a; b[1535] = a;
        return;
    }
    stock_zir(inst, ctx);
}
