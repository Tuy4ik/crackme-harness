
#include <stdio.h>
#include <string.h>





int main(void) {
    char buf[64];

    if (!fgets(buf, sizeof buf, stdin))
        return 1;
    buf[strcspn(buf, "\n")] = '\0';

    if (strcmp(buf, "s3cr3t_p4ss") == 0) {
        printf("Access granted\n");
        return 0;
    }

    printf("Access denied\n");
    return 1;
}
