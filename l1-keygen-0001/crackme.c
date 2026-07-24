
#include <stdio.h>
#include <string.h>
#include <stdint.h>





int main(void) {
    char name[64], key[64], expected[16];

    if (!fgets(name, sizeof name, stdin)) { printf("Access denied\n"); return 1; }
    name[strcspn(name, "\n")] = '\0';
    if (!fgets(key, sizeof key, stdin))   { printf("Access denied\n"); return 1; }
    key[strcspn(key, "\n")] = '\0';

    uint32_t h = 5381;
    for (char *p = name; *p; p++)
        h = ((h << 5) + h) + (unsigned char)*p;

    snprintf(expected, sizeof expected, "%08x", h);

    if (strcmp(key, expected) == 0) { printf("Access granted\n"); return 0; }
    printf("Access denied\n");
    return 1;
}
