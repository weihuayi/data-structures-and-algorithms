/* D022: integer-minute, half-open usage intervals. Teaching data only.
 * Complete records are assumed; runtime checks cannot verify completeness.
 * Fixed teaching limits are not limits of the mathematical model. */
#include <stdio.h>
#include <string.h>

enum { MAX_RECORDS = 64, MAX_DURATION = 10080, MAX_SEATS = 64,
       MAX_SEGMENTS = 2 * MAX_RECORDS + 1 };
typedef struct { int seat, start, end; } UsageRecord;
typedef struct { int time, delta; } Event;
typedef struct { int start, end, count; } OccupancySegment;
typedef struct { OccupancySegment a[MAX_SEGMENTS]; int n; } Profile;

static int validate_records(const UsageRecord records[], int n,
                            int capacity, int duration)
{
    if (n < 0 || n > MAX_RECORDS || capacity < 1 || capacity > MAX_SEATS ||
        duration < 1 || duration > MAX_DURATION) return 0;
    for (int i = 0; i < n; ++i) {
        UsageRecord r = records[i];
        if (r.seat < 0 || r.seat >= capacity || r.start < 0 ||
            r.start >= r.end || r.end > duration) return 0;
        for (int j = 0; j < i; ++j) {
            UsageRecord q = records[j];
            if (r.seat == q.seat && r.start < q.end && q.start < r.end)
                return 0;
        }
    }
    return 1;
}

static int count_at(const UsageRecord records[], int n, int t)
{
    int count = 0;
    for (int i = 0; i < n; ++i) {
        if (records[i].start <= t && t < records[i].end) ++count;
    }
    return count;
}

/* At most 2*n+1 nonempty segments: each boundary is an event or 0/T. */
static void append_segment(Profile *p, int left, int right, int count)
{
    if (left >= right) return;
    if (p->n > 0 && p->a[p->n-1].end == left &&
        p->a[p->n-1].count == count) {
        p->a[p->n-1].end = right;
    } else {
        p->a[p->n++] = (OccupancySegment){left, right, count};
    }
}

static Profile direct_profile(const UsageRecord records[], int n, int duration)
{
    Profile p = {0};
    for (int t = 0; t < duration; ++t)
        append_segment(&p, t, t+1, count_at(records, n, t));
    return p;
}

static void build_events(const UsageRecord records[], int n, Event events[])
{
    for (int i = 0; i < n; ++i) {
        events[2*i] = (Event){records[i].start, +1};
        events[2*i+1] = (Event){records[i].end, -1};
    }
}

static void sort_events(Event events[], int m)
{
    for (int i = 1; i < m; ++i) {
        Event key = events[i];
        int j = i;
        while (j > 0 && events[j-1].time > key.time) {
            events[j] = events[j-1];
            --j;
        }
        events[j] = key;
    }
}

static Profile scan_events(
    const Event events[],
    int m, int duration)
{
    Profile p = {0};
    int left = 0, count = 0, i = 0;
    while (i < m) {
        int t = events[i].time;
        append_segment(&p, left, t, count);
        int delta = 0;
        while (i < m &&
               events[i].time == t) {
            delta += events[i].delta;
            ++i;
        }
        count += delta;
        left = t;
    }
    append_segment(&p, left, duration,
                   count);
    return p;
}

static int find_peak(const Profile *p)
{
    int peak = 0;
    for (int i = 0; i < p->n; ++i)
        if (p->a[i].count > peak) peak = p->a[i].count;
    return peak;
}

static void print_profile(const char *name, const Profile *p, int capacity)
{
    int peak = find_peak(p);
    printf("%s\n", name);
    for (int i = 0; i < p->n; ++i) {
        OccupancySegment s = p->a[i];
        printf("[%d,%d) count=%d\n", s.start, s.end, s.count);
    }
    printf("peak=%d min_free=%d\n", peak, capacity-peak);
    for (int i = 0; i < p->n; ++i)
        if (p->a[i].count == peak)
            printf("peak_interval=[%d,%d)\n", p->a[i].start, p->a[i].end);
}

static int equal_profiles(const Profile *a, const Profile *b)
{
    if (a->n != b->n) return 0;
    for (int i = 0; i < a->n; ++i)
        if (a->a[i].start != b->a[i].start || a->a[i].end != b->a[i].end ||
            a->a[i].count != b->a[i].count) return 0;
    return 1;
}

static int run(const UsageRecord r[], int n, int capacity, int duration)
{
    if (!validate_records(r, n, capacity, duration)) {
        puts("invalid records");
        return 2;
    }
    Event events[2*MAX_RECORDS];
    build_events(r, n, events);
    sort_events(events, 2*n);
    Profile direct = direct_profile(r, n, duration);
    Profile sweep = scan_events(events, 2*n, duration);
    print_profile("direct", &direct, capacity);
    print_profile("events", &sweep, capacity);
    puts(equal_profiles(&direct, &sweep) ? "match" : "mismatch");
    return equal_profiles(&direct, &sweep) ? 0 : 1;
}

int main(int argc, char **argv)
{
    const UsageRecord base[] = {{2,15,25},{0,0,20},{3,20,30},{1,5,15}};
    const UsageRecord changed[] = {{2,10,25},{0,0,20},{3,20,30},{1,5,15}};
    const UsageRecord adjacent[] = {{0,0,10},{0,10,20}};
    const UsageRecord single[] = {{0,5,25}};
    const UsageRecord split[] = {{0,0,5},{1,15,20}};
    const UsageRecord invalid[] = {{0,0,10},{0,5,15}};
    /* CUSTOM: edit only these records; n is derived from the array size. */
    const UsageRecord custom[] = {{0,0,5},{1,15,20}};
    const char *mode = argc == 2 ? argv[1] : "";
    if (!strcmp(mode,"base")) return run(base,4,4,30);
    if (!strcmp(mode,"changed")) return run(changed,4,4,30);
    if (!strcmp(mode,"custom"))
        return run(custom,(int)(sizeof custom/sizeof custom[0]),4,30);
    if (!strcmp(mode,"query")) {
        printf("count_at(20)=%d\n", count_at(base,4,20));
        return 0;
    }
    if (!strcmp(mode,"boundary")) {
        puts("adjacent"); if (run(adjacent,2,4,30)) return 1;
        puts("empty"); if (run(NULL,0,4,30)) return 1;
        puts("single"); if (run(single,1,4,30)) return 1;
        puts("split"); if (run(split,2,4,30)) return 1;
        puts("overlap"); return run(invalid,2,4,30)==2 ? 0 : 1;
    }
    fprintf(stderr,"usage: %s base|changed|query|boundary|custom\n",argv[0]);
    return 2;
}
