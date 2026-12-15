_start:
	la a1, in_buf
	la t3, out_buf
	lui t2, 0x10
	addi t2, t2, -1
	lui t1, 0x00FF0
	addi t1, t1, 255
	lui a3, 0x0F0F1
	addi a3, a3, -241
	lui a4, 0x33333
	addi a4, a4, 819
	lui a5, 0x55555
	addi a5, a5, 1365
L10:
	lw a2, 0(a1)
	and t0, a2, t2
	slli t0, t0, 16
	srli a2, a2, 16
	and a2, a2, t2
	or a2, a2, t0
	and t0, a2, t1
	slli t0, t0, 8
	srli a2, a2, 8
	and a2, a2, t1
	or a2, a2, t0
	and t0, a2, a3
	slli t0, t0, 4
	srli a2, a2, 4
	and a2, a2, a3
	or a2, a2, t0
	and t0, a2, a4
	slli t0, t0, 2
	srli a2, a2, 2
	and a2, a2, a4
	or a2, a2, t0
	and t0, a2, a5
	slli t0, t0, 1
	srli a2, a2, 1
	and a2, a2, a5
	or a2, a2, t0
	sw a2, 256(a1)
	lw a2, 4(a1)
	and t0, a2, t2
	slli t0, t0, 16
	srli a2, a2, 16
	and a2, a2, t2
	or a2, a2, t0
	and t0, a2, t1
	slli t0, t0, 8
	srli a2, a2, 8
	and a2, a2, t1
	or a2, a2, t0
	and t0, a2, a3
	slli t0, t0, 4
	srli a2, a2, 4
	and a2, a2, a3
	or a2, a2, t0
	and t0, a2, a4
	slli t0, t0, 2
	srli a2, a2, 2
	and a2, a2, a4
	or a2, a2, t0
	and t0, a2, a5
	slli t0, t0, 1
	srli a2, a2, 1
	and a2, a2, a5
	or a2, a2, t0
	sw a2, 260(a1)
	lw a2, 8(a1)
	and t0, a2, t2
	slli t0, t0, 16
	srli a2, a2, 16
	and a2, a2, t2
	or a2, a2, t0
	and t0, a2, t1
	slli t0, t0, 8
	srli a2, a2, 8
	and a2, a2, t1
	or a2, a2, t0
	and t0, a2, a3
	slli t0, t0, 4
	srli a2, a2, 4
	and a2, a2, a3
	or a2, a2, t0
	and t0, a2, a4
	slli t0, t0, 2
	srli a2, a2, 2
	and a2, a2, a4
	or a2, a2, t0
	and t0, a2, a5
	slli t0, t0, 1
	srli a2, a2, 1
	and a2, a2, a5
	or a2, a2, t0
	sw a2, 264(a1)
	lw a2, 12(a1)
	and t0, a2, t2
	slli t0, t0, 16
	srli a2, a2, 16
	and a2, a2, t2
	or a2, a2, t0
	and t0, a2, t1
	slli t0, t0, 8
	srli a2, a2, 8
	and a2, a2, t1
	or a2, a2, t0
	and t0, a2, a3
	slli t0, t0, 4
	srli a2, a2, 4
	and a2, a2, a3
	or a2, a2, t0
	and t0, a2, a4
	slli t0, t0, 2
	srli a2, a2, 2
	and a2, a2, a4
	or a2, a2, t0
	and t0, a2, a5
	slli t0, t0, 1
	srli a2, a2, 1
	and a2, a2, a5
	or a2, a2, t0
	sw a2, 268(a1)
	addi a1, a1, 16
	bne a1, t3, L10
L12:
.data
in_buf:
	.word -142877356
	.word 65915896
	.word -1146760238
	.word -21883263
	.word -1180921942
	.word -163337971
	.word 870417415
	.word 1053537650
	.word 2100530279
	.word 1322345018
	.word -809579646
	.word -412158343
	.word -363658268
	.word -1637281664
	.word 1186287741
	.word 643418581
	.word -1950923055
	.word 1872951891
	.word 424888237
	.word 1516767405
	.word 1902283411
	.word 1369517055
	.word 1202307515
	.word -1703104947
	.word -636075575
	.word -957912373
	.word -1998983825
	.word -197694871
	.word -279907956
	.word 1089653379
	.word 440654324
	.word 1356269410
	.word -740463533
	.word -2142669707
	.word -1490728793
	.word 1519488643
	.word 1092553032
	.word 427278618
	.word -875229798
	.word -1056437243
	.word -23381932
	.word -1338058003
	.word -1273949550
	.word 1150433543
	.word -400996416
	.word 144182789
	.word 1254692622
	.word 983281666
	.word -1333569603
	.word -165175592
	.word 637748162
	.word -1973155523
	.word 233225030
	.word -1365672524
	.word 358180916
	.word -475889805
	.word 401467406
	.word 605613699
	.word -1705953400
	.word 760080932
	.word 1276359441
	.word 1012511773
	.word -925223497
	.word -715851504
out_buf:
	.space 256
