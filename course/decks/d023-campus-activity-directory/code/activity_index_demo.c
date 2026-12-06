/* D023: record-preserving insertion-sort calculation experiment.
 * Constructed teaching data only; not a timing benchmark.
 */
#include <stdio.h>
#include <stdbool.h>
#include <stddef.h>
#include <string.h>

typedef struct {
    int id;          /* immutable record identity */
    int start_time;  /* minutes after midnight */
} Activity;

typedef struct {
    int key_comparisons;
    int record_shifts;
    int array_writes;
} Counters;

static const Activity INITIAL[] = {
    {8,  9 * 60},
    {15, 13 * 60},
    {3, 10 * 60 + 30},
    {9, 16 * 60},
    {5, 14 * 60},
    {12, 13 * 60}
};

static void print_time(int minutes)
{
    printf("%02d:%02d", minutes / 60, minutes % 60);
}

static void print_records(const Activity a[], size_t n)
{
    for (size_t i = 0; i < n; ++i) {
        printf("%sE%02d(", i == 0 ? "" : "  ", a[i].id);
        print_time(a[i].start_time);
        printf(")");
    }
    putchar('\n');
}

static bool same_identity_set(const Activity before[],
                              const Activity after[], size_t n)
{
    for (size_t i = 0; i < n; ++i) {
        int count_before = 0;
        int count_after = 0;
        for (size_t j = 0; j < n; ++j) {
            if (before[j].id == before[i].id) {
                ++count_before;
            }
            if (after[j].id == before[i].id) {
                ++count_after;
            }
        }
        if (count_before != 1 || count_after != 1) {
            return false;
        }
    }
    return true;
}

/* Count only Activity.id comparisons.
 * Loop-bound checks and temporary-variable assignments are not counted.
 * Each shift and each final placement writes one array element.
 */
static void insertion_sort_by_id(Activity a[], size_t n, Counters *c)
{
    for (size_t i = 1; i < n; ++i) {
        Activity key = a[i];
        size_t j = i;

        while (j > 0) {
            ++c->key_comparisons;
            if (a[j - 1].id <= key.id) {
                break;
            }
            a[j] = a[j - 1];
            ++c->record_shifts;
            ++c->array_writes;
            --j;
        }

        a[j] = key;
        ++c->array_writes;
    }
}

static bool run_self_test(void)
{
    const size_t n = sizeof INITIAL / sizeof INITIAL[0];
    Activity data[sizeof INITIAL / sizeof INITIAL[0]];
    Counters c = {0, 0, 0};

    for (size_t i = 0; i < n; ++i) {
        data[i] = INITIAL[i];
    }

    insertion_sort_by_id(data, n, &c);

    const Activity expected[] = {
        {3, 10 * 60 + 30}, {5, 14 * 60}, {8, 9 * 60},
        {9, 16 * 60}, {12, 13 * 60}, {15, 13 * 60}
    };
    for (size_t i = 0; i < n; ++i) {
        if (data[i].id != expected[i].id ||
            data[i].start_time != expected[i].start_time) {
            return false;
        }
    }

    return c.key_comparisons == 10 &&
           c.record_shifts == 7 &&
           c.array_writes == 12 &&
           same_identity_set(INITIAL, data, n);
}

int main(int argc, char **argv)
{
    if (argc == 2 && argv[1][0] == '-' && argv[1][1] == '-') {
        if (argv[1][2] == 's' && argv[1][3] == 'e' &&
            argv[1][4] == 'l' && argv[1][5] == 'f' &&
            argv[1][6] == '-' && argv[1][7] == 't' &&
            argv[1][8] == 'e' && argv[1][9] == 's' &&
            argv[1][10] == 't' && argv[1][11] == '\0') {
            if (run_self_test()) {
                puts("PASS: result E03 E05 E08 E09 E12 E15");
                puts("PASS: comparisons=10 shifts=7 array_writes=12");
                puts("PASS: record identities preserved");
                return 0;
            }
            fputs("FAIL: D023 insertion-sort self-test\n", stderr);
            return 1;
        }
        fputs("usage: activity_index_demo [--self-test]\n", stderr);
        return 2;
    }
    if (argc != 1) {
        fputs("usage: activity_index_demo [--self-test]\n", stderr);
        return 2;
    }

    const size_t n = sizeof INITIAL / sizeof INITIAL[0];
    Activity data[sizeof INITIAL / sizeof INITIAL[0]];
    Counters c = {0, 0, 0};

    for (size_t i = 0; i < n; ++i) {
        data[i] = INITIAL[i];
    }

    puts("input:");
    print_records(data, n);

    insertion_sort_by_id(data, n, &c);

    puts("sorted by id:");
    print_records(data, n);
    printf("key_comparisons=%d\n", c.key_comparisons);
    printf("record_shifts=%d\n", c.record_shifts);
    printf("array_writes=%d\n", c.array_writes);
    printf("record_identities_preserved=%s\n",
           same_identity_set(INITIAL, data, n) ? "yes" : "no");

    if (c.key_comparisons != 10 ||
        c.record_shifts != 7 ||
        c.array_writes != 12 ||
        !same_identity_set(INITIAL, data, n)) {
        fputs("FAIL: output differs from the declared teaching contract\n",
              stderr);
        return 1;
    }
    return 0;
}
