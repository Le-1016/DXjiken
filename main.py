date = ""
W = ""
w_calc = 0
A = ""
A_calc = 0
V = ""
V_calc = 0
basic.show_icon(IconNames.EIGHTH_NOTE)
i2c_adr = 64
CONFIG_REG = 4096
ADC_CONFIG_REG = 33254400
basic.show_icon(IconNames.YES)
pins.i2c_write_number(i2c_adr, CONFIG_REG, NumberFormat.UINT32_BE, False)
pins.i2c_write_number(i2c_adr, ADC_CONFIG_REG, NumberFormat.UINT32_BE, False)
basic.pause(100)
basic.clear_screen()

def on_forever():
    global V_calc, V, A_calc, A, w_calc, W, date
    led.toggle(2, 2)
    pins.i2c_write_number(i2c_adr, 5, NumberFormat.UINT8_BE, True)
    V_calc = ((pins.i2c_read_number(i2c_adr, NumberFormat.INT32_BE, False) + 1) / 256 - 1) / 16 * 0.1953125
    V = convert_to_text(V_calc / 1000)
    pins.i2c_write_number(i2c_adr, 4, NumberFormat.UINT8_BE, True)
    A_calc = ((pins.i2c_read_number(i2c_adr, NumberFormat.INT32_BE, False) + 1) / 256 - 1) / 16 * 0.0390625
    A = convert_to_text(A_calc / 1)
    w_calc = V_calc * A_calc
    W = convert_to_text(w_calc / 1000)
    date = "" + W + "," + V + "," + A + ","
    serial.write_line(date)
    basic.pause(500)
basic.forever(on_forever)
