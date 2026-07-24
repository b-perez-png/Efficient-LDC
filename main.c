#include "msp430fr4133.h"
#include "user_main.h"
#include <msp430.h>

void initClockTo8MHz(void)
{
    // 1. Configure FRAM wait state for 8MHz operation (Critical to prevent CPU crash!)
    FRCTL0 = FRCTLPW | NWAITS_1;

    // 2. Unlock CS registers
    CSCTL0_H = 0xA5;

    // 3. Set DCO frequency range select (DCORSEL_3 is the 8MHz range)
    CSCTL1 = DCORSEL_3 | DCOFTRIM_3;

    // 4. Disable FLL control loop so we can configure it safely
    __bis_SR_register(SCG0);

    // 5. Select REFO (32768 Hz) as the FLL reference source
    CSCTL3 = SELREF__REFOCLK;

    // 6. Set FLL Multiplier (FLLN) to lock DCODIV to 8 MHz:
    // Target = 8,000,000 Hz. Reference = 32,768 Hz.
    // Ratio = 8,000,000 / 32,768 = 244.14 -> Use multiplier 243 (FLLN = 243)
    // Note: The hardware internally does (FLLN + 1) * Reference
    CSCTL2 = FLLD_0 + 243; 

    __delay_cycles(3);

    // 7. Re-enable FLL control loop
    __bic_SR_register(SCG0);

    // 8. Wait for the FLL to lock onto the 8MHz target
    while(CSCTL7 & (FLLUNLOCK0 | FLLUNLOCK1));

    // 9. Set DCOCLKDIV as the source for MCLK and SMCLK, REFO for ACLK
    CSCTL4 = SELMS__DCOCLKDIV | SELA__REFOCLK;

    // 10. Divide MCLK and SMCLK by 1 (MCLK = 8MHz, SMCLK = 8MHz)
    CSCTL5 = DIVM__1 | DIVS__1;

    // Lock CS registers back
    CSCTL0_H = 0;
}


int main(void)
{
    WDTCTL = WDTPW | WDTHOLD;
    
    initClockTo8MHz();

    PM5CTL0 &= ~LOCKLPM5;

    user_main();

    while (1);
}