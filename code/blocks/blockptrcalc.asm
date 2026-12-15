BlockPtrCalc	module
; Map-row offset helpers. A map plane row is 74 block words = 148
; bytes, so cell (x,y) lives at byte offset y*148 + x*2. The multiply
; by 148 is a table lookup; _mult148NegTbl sits directly before
; _mult148Tbl so a negative row index (-8..-1) indexes backwards into
; it and still resolves correctly.

; a6 = &g_ForegroundBlocks[y*148 + x*2] for cell (d0.b = x, d1.b = y),
; both signed. The background map cell is at the same offset + $2AC8.
ConvertXYToBlockPtr:
		ext.w	d0
		ext.w	d1
		add.w	d1,d1
		move.w	_mult148Tbl(pc,d1.w),d1
		add.w	d0,d1
		add.w	d0,d1
		lea	(g_ForegroundBlocks).l,a6
		adda.w	d1,a6
		rts

; d0.w = d0.w * 148, sign-extended to long (d1/d2/d3 variants below).
MultiplyD0By148:
		add.w	d0,d0
		move.w	_mult148Tbl(pc,d0.w),d0
		ext.l	d0
		rts

MultiplyD1By148:
		add.w	d1,d1
		move.w	_mult148Tbl(pc,d1.w),d1
		ext.l	d1
		rts

MultiplyD2By148:
		add.w	d2,d2
		move.w	_mult148Tbl(pc,d2.w),d2
		ext.l	d2
		rts

MultiplyD3By148:
		add.w	d3,d3
		move.w	_mult148Tbl(pc,d3.w),d3
		ext.l	d3
		rts

_mult148NegTbl:
		dc.w  -8*148, -7*148, -6*148, -5*148, -4*148, -3*148, -2*148, -1*148
_mult148Tbl:
		dc.w  00*148, 01*148, 02*148, 03*148, 04*148, 05*148, 06*148, 07*148
		dc.w  08*148, 09*148, 10*148, 11*148, 12*148, 13*148, 14*148, 15*148
		dc.w  16*148, 17*148, 18*148, 19*148, 20*148, 21*148, 22*148, 23*148
		dc.w  24*148, 25*148, 26*148, 27*148, 28*148, 29*148, 30*148, 31*148
		dc.w  32*148, 33*148, 34*148, 35*148, 36*148, 37*148, 38*148, 39*148
		dc.w  40*148, 41*148, 42*148, 43*148, 44*148, 45*148, 46*148, 47*148
		dc.w  48*148, 49*148, 50*148, 51*148, 52*148, 53*148, 54*148, 55*148
		dc.w  56*148, 57*148, 58*148, 59*148, 60*148, 61*148, 62*148, 63*148
		dc.w  64*148, 65*148, 66*148, 67*148, 68*148, 69*148, 70*148, 71*148
		dc.w  72*148, 73*148, 74*148, 75*148, 76*148, 77*148

		modend
