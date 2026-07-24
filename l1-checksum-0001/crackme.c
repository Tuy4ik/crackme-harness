
#include <stdio.h>
#include <string.h>





int main(void) {
    char buf[64];

    if (!fgets(buf, sizeof buf, stdin)) { printf("Access denied\n"); return 1; }
    buf[strcspn(buf, "\n")] = '\0';

    size_t n = strlen(buf);
    unsigned sum = 0;
    for (size_t i = 0; i < n; i++)
        sum += (unsigned char)buf[i];

    if (n >= 4 && n <= 32 && sum == 1000) { printf("Access granted\n"); return 0; }
    printf("Access denied\n");
    return 1;
}
