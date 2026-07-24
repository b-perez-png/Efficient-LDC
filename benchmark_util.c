#include "benchmark_util.h"
#include "msp430fr4133.h"

#include <msp430.h>
#include <stdio.h>

#ifdef USE_DUMMY_DATA
#include "test_data.h"
#endif

void timer_initialize()
{
   // TA0EX0 = TAIDEX__3;                                 // divide clock by 8 (total will be 64)
    TA0CTL |= TASSEL__SMCLK | MC__CONTINUOUS | ID__8;   // Use 8MHz SMCLK, Continuous mode, divide clock by 8
}

void timer_reset()
{
    TA0R = 0;
}

TIMER_COUNTER_DTYPE timer_elapsed_cycle()
{
    return TA0R;
}

void delay_10000us()
{
    __delay_cycles(80000);
}

void uart_initialize()
{
    // A0 control word register  -- Software reset bit 
    UCA0CTLW0 |= UCSWRST;

    // SMCLK source 8Mhz
    UCA0CTLW0 |= UCSSEL__SMCLK;

    // Baud Rate clock prescaler -- 115200 @ 8MHz SMCLK
    UCA0BRW = 4;
    UCA0MCTLW = UCOS16 | UCBRF_5 | 0x5500; // enables oversampling, 

    // disables PIO to route to UCA0 UART pins
    P1SEL0 |= (BIT0 | BIT1);
    // P1SEL1 &= ~(BIT0 | BIT1);

    UCA0CTLW0 &= ~UCSWRST; // out of reset state
}


char buffer[32];

void uart_write_string(char* s)
{
    while (*s)
    {
        while (!(UCA0IFG & UCTXIFG)); // state of UART engine --specific bit that turns to 1 when transfer bit is ready to send anothe character
        UCA0TXBUF = *s++; // send character
    }
}

void uart_send_result(uint8_t result, TIMER_COUNTER_DTYPE runtime)
{
    uart_initialize();

    sprintf(buffer, "%d %uus\r\n", result, runtime);    // timer resolution = 8us (8MHz / 64 = 125Khz)
    uart_write_string(buffer);

    timer_initialize();
}

void uart_send_debug_p(MICROVSA_ACC_DTYPE arr[], uint8_t len)
{
    uint8_t i;
    for (i=0; i<len; i++)
    {
        sprintf(buffer, "%d\r\n", arr[i]);
        uart_write_string(buffer);
    }
}

void get_inference_data(uint8_t arr[], uint16_t len)
{
#ifdef USE_DUMMY_DATA
    uint16_t i;
    for (i=0; i<len; i++)
    {
        arr[i] = test_data_sample[i];
    }
#else
    uint16_t i;
    for (i=0; i<len; i++)
    {
        while (!(UCA0IFG & UCRXIFG));
        arr[i] = UCA0RXBUF_L;
    }
#endif
}
