# generated: 2 x 2 array of CF_SRAM_1024x32, pads=split, seed=1
.core 900 900
.halo 10
.pad din0l 180 0
.pad din0h 360 0
.pad din1l 540 0
.pad din1h 720 0
.pad dout0l 180 900
.pad dout0h 360 900
.pad dout1l 540 900
.pad dout1h 720 900
.pad addr 0 180
.pad ctl 0 360
.pad en 0 540
.pad addr_hi 0 720
.macro m0_0 388 307 X Y
.pin m0_0 di_l 93 0
.pin m0_0 do_l 95 0
.pin m0_0 ad 189 0
.pin m0_0 en 204 0
.pin m0_0 ctl 214 0
.pin m0_0 do_h 293 0
.pin m0_0 di_h 295 0
.macro m0_1 388 307 X Y
.pin m0_1 di_l 93 0
.pin m0_1 do_l 95 0
.pin m0_1 ad 189 0
.pin m0_1 en 204 0
.pin m0_1 ctl 214 0
.pin m0_1 do_h 293 0
.pin m0_1 di_h 295 0
.macro m1_0 388 307 X Y
.pin m1_0 di_l 93 0
.pin m1_0 do_l 95 0
.pin m1_0 ad 189 0
.pin m1_0 en 204 0
.pin m1_0 ctl 214 0
.pin m1_0 do_h 293 0
.pin m1_0 di_h 295 0
.macro m1_1 388 307 X Y
.pin m1_1 di_l 93 0
.pin m1_1 do_l 95 0
.pin m1_1 ad 189 0
.pin m1_1 en 204 0
.pin m1_1 ctl 214 0
.pin m1_1 do_h 293 0
.pin m1_1 di_h 295 0
.macro dec 30 36 X Y R90
.pin dec a 0 12
.pin dec g 0 24
.pin dec e0 30 12
.pin dec e1 30 24
.macro mux0 72 30 X Y R90
.pin mux0 in0 24 0
.pin mux0 in1 48 0
.pin mux0 sel 0 15
.pin mux0 ol 24 30
.pin mux0 oh 48 30
.macro mux1 72 30 X Y R90
.pin mux1 in0 24 0
.pin mux1 in1 48 0
.pin mux1 sel 0 15
.pin mux1 ol 24 30
.pin mux1 oh 48 30
.net addr 10 addr m0_0.ad m0_1.ad m1_0.ad m1_1.ad
.net ctl 2 ctl m0_0.ctl m0_1.ctl m1_0.ctl m1_1.ctl
.net addr_hi 2 addr_hi dec.a mux0.sel mux1.sel
.net en 1 en dec.g
.net en0 1 dec.e0 m0_0.en m1_0.en
.net en1 1 dec.e1 m0_1.en m1_1.en
.net din0l 16 din0l m0_0.di_l m0_1.di_l
.net rd0_0l 16 m0_0.do_l mux0.in0
.net rd0_1l 16 m0_1.do_l mux0.in1
.net dout0l 16 mux0.ol dout0l
.net din0h 16 din0h m0_0.di_h m0_1.di_h
.net rd0_0h 16 m0_0.do_h mux0.in0
.net rd0_1h 16 m0_1.do_h mux0.in1
.net dout0h 16 mux0.oh dout0h
.net din1l 16 din1l m1_0.di_l m1_1.di_l
.net rd1_0l 16 m1_0.do_l mux1.in0
.net rd1_1l 16 m1_1.do_l mux1.in1
.net dout1l 16 mux1.ol dout1l
.net din1h 16 din1h m1_0.di_h m1_1.di_h
.net rd1_0h 16 m1_0.do_h mux1.in0
.net rd1_1h 16 m1_1.do_h mux1.in1
.net dout1h 16 mux1.oh dout1h
