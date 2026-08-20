#include <msp430.h>
#include <stdio.h>


// plug into I/O 0.0 & 0.1 
// press button once for logging or dumping MODE


// =========================
// CONFIG
// =========================
#define MAX_SAMPLES 3000

typedef struct {
    unsigned int adc_solar;
    unsigned int adc_cap;
} Sample;

// =========================
// FRAM STORAGE
// =========================
#pragma PERSISTENT(data_log)
Sample data_log[MAX_SAMPLES];

#pragma PERSISTENT(sample_index)
unsigned int sample_index = 0;

// =========================
// GLOBALS
// =========================
volatile int sample_flag = 0;

// =========================
// FUNCTION PROTOTYPES
// =========================
void init_clock();
void init_gpio();
void init_adc();
void init_uart();
void init_timer();

void uart_send_string(char *str);
void logging_mode();
void dump_mode();

// =========================
// MAIN
// =========================
int main(void)
{
    WDTCTL = WDTPW | WDTHOLD;

    init_clock();
    init_gpio();

    // Check button (P1.2 = S1)
    if (!(P1IN & BIT2)) {
        init_uart();
        dump_mode();     // Button pressed → dump
    } else {
        init_adc();
        init_timer();
        logging_mode();  // Default → log
    }

    while (1);
}

// =========================
// LOGGING MODE
// =========================
void logging_mode()
{
    __enable_interrupt();

    while (1)
    {
        if (sample_flag && sample_index < MAX_SAMPLES)
        {
            sample_flag = 0;

            ADCCTL0 |= ADCENC | ADCSC;
            while (ADCCTL1 & ADCBUSY);

            data_log[sample_index].adc_solar = ADCMEM0;
            data_log[sample_index].adc_cap   = ADCMEM1;

            sample_index++;
        }

        if (sample_index >= MAX_SAMPLES) {
            __low_power_mode_4();  // stop when full
        }

        __low_power_mode_3();
    }
}

// =========================
// DUMP MODE
// =========================
void dump_mode()
{
    char buffer[32];

    for (unsigned int i = 0; i < sample_index; i++)
    {
        sprintf(buffer, "%u,%u\r\n",
            data_log[i].adc_solar,
            data_log[i].adc_cap);

        uart_send_string(buffer);

        __delay_cycles(1000); // small delay for stability
    }

    uart_send_string("END\r\n");

    while (1);
}

// =========================
// CLOCK
// =========================
void init_clock()
{
    CSCTL0_H = CSKEY >> 8;
    CSCTL1 = DCOFSEL_0;
    CSCTL2 = SELS__DCOCLK | SELM__DCOCLK;
    CSCTL3 = DIVS__1 | DIVM__1;
    CSCTL0_H = 0;
}

// =========================
// GPIO
// =========================
void init_gpio()
{
    // ADC pins
    P1SEL0 |= BIT0 | BIT1;
    P1SEL1 |= BIT0 | BIT1;

    // Button P1.2 (S1)
    P1DIR &= ~BIT2;
    P1REN |= BIT2;
    P1OUT |= BIT2;

    // UART pins
    P1SEL0 |= BIT4 | BIT5;
    P1SEL1 &= ~(BIT4 | BIT5);
}

// =========================
// ADC
// =========================
void init_adc()
{
    ADCCTL0 &= ~ADCENC;

    ADCCTL0 = ADCSHT_2 | ADCON;
    ADCCTL1 = ADCSHP;
    ADCCTL2 = ADCRES_2;

    ADCMCTL0 = ADCINCH_0;
    ADCMCTL1 = ADCINCH_1 | ADCEOS;

    ADCCTL0 |= ADCENC;
}

// =========================
// UART (9600)
// =========================
void init_uart()
{
    UCA0CTLW0 |= UCSWRST;
    UCA0CTLW0 |= UCSSEL__SMCLK;

    UCA0BR0 = 6;
    UCA0BR1 = 0;
    UCA0MCTLW = UCBRS5 | UCBRF_13 | UCOS16;

    UCA0CTLW0 &= ~UCSWRST;
}

// =========================
// TIMER (~1 sec)
// =========================
void init_timer()
{
    TA0CCR0 = 32768 - 1;
    TA0CCTL0 = CCIE;
    TA0CTL = TASSEL__ACLK | MC__UP | TACLR;
}

// =========================
// TIMER ISR
// =========================
#pragma vector = TIMER0_A0_VECTOR
__interrupt void TIMER_ISR(void)
{
    sample_flag = 1;
    __low_power_mode_off_on_exit();
}

// =========================
// UART SEND
// =========================
void uart_send_string(char *str)
{
    while (*str)
    {
        while (!(UCA0IFG & UCTXIFG));
        UCA0TXBUF = *str++;
    }
}