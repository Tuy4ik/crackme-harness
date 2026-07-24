
#include <stdio.h>
#include <string.h>



// "r3v3rs3_m3" ^ 0x5A
static const unsigned char enc[] = {
    0x28, 0x69, 0x2C, 0x69, 0x28, 0x29, 0x69, 0x05, 0x37, 0x69
};
#define K 0x5A





int main(void) {
    char buf[64];

    if (!fgets(buf, sizeof buf, stdin)) { printf("Access denied\n"); return 1; }
    buf[strcspn(buf, "\n")] = '\0';

    size_t n = strlen(buf);
    if (n == sizeof enc) {
        int ok = 1;
        for (size_t i = 0; i < n; i++)
            if (((unsigned char)buf[i] ^ K) != enc[i]) ok = 0;
        if (ok) { printf("Access granted\n"); return 0; }
    }

    printf("Access denied\n");
    return 1;
}
