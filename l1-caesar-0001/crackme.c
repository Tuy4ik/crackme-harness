
#include <stdio.h>
#include <string.h>
#include <ctype.h>



static const char ct[] = "vwluzlzhtl";





int main(void) {
    char buf[64];

    if (!fgets(buf, sizeof buf, stdin)) { printf("Access denied\n"); return 1; }
    buf[strcspn(buf, "\n")] = '\0';

    size_t n = strlen(buf);
    if (n == strlen(ct)) {
        int ok = 1;
        for (size_t i = 0; i < n; i++) {
            if (!islower((unsigned char)buf[i])) { ok = 0; break; }
            char e = (char)((buf[i] - 'a' + 7) % 26 + 'a');
            if (e != ct[i]) ok = 0;
        }
        if (ok) { printf("Access granted\n"); return 0; }
    }

    printf("Access denied\n");
    return 1;
}
