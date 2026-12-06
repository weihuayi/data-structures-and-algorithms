/* D023: complete records, insertion sort and successful lookup traces.
 * The count unit is one inspected key, one existing record shift, or one array write.
 * No timing comparison. The six records are constructed teaching data. */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>

typedef struct { int id; int start_time; } Activity;
typedef struct { int comparisons, shifts, writes; } Counts;
enum { N = 6 };
static const Activity original[N] = {{8,540},{15,780},{3,630},{9,960},{5,840},{12,780}};

static Counts insertion_sort(Activity *a, int n) {
    Counts c = {0,0,0};
    for (int i=1; i<n; ++i) {
        Activity x=a[i];
        int j=i;
        while (j>0) {
            ++c.comparisons;
            if (a[j-1].id<=x.id) break;
            a[j]=a[j-1]; ++c.shifts; ++c.writes; --j;
        }
        a[j]=x; ++c.writes;
    }
    return c;
}
/* Return index, or -1. Each candidate contributes one conceptual key comparison. */
static int sequential(const Activity *a, int n, int target, int *count, int *trace) {
    *count=0;
    for (int i=0; i<n; ++i) {
        trace[(*count)++]=a[i].id;
        if (a[i].id==target) return i;
    }
    return -1;
}
static int binary(const Activity *a, int n, int target, int *count, int *trace) {
    int low=0, high=n-1;
    *count=0;
    while (low<=high) {
        int mid=low+(high-low)/2;
        trace[(*count)++]=a[mid].id;
        if (a[mid].id==target) return mid;
        if (a[mid].id<target) low=mid+1;
        else high=mid-1;
    }
    return -1;
}
static void print_records(const char *label, const Activity *a, int n) {
    printf("%s:",label);
    for (int i=0;i<n;++i) printf(" E%02d(%02d:%02d)",a[i].id,a[i].start_time/60,a[i].start_time%60);
    putchar('\n');
}
static void print_trace(const int *a,int n) {
    for (int i=0;i<n;++i) printf("%sE%02d",i?"->":"",a[i]);
}
#define REQUIRE(x) do { if (!(x)) { fprintf(stderr,"FAIL: %s\n",#x); return EXIT_FAILURE; } } while (0)
static int self_test(void) {
    Activity a[N]; memcpy(a,original,sizeof a);
    Counts c=insertion_sort(a,N);
    const int ids[N]={3,5,8,9,12,15}, times[N]={630,840,540,960,780,780};
    const int expected_binary[N]={1,3,2,3,3,2};
    const int expected_paths[N][3]={{8,0,0},{8,12,15},{8,3,0},{8,12,9},{8,3,5},{8,12,0}};
    REQUIRE(c.comparisons==11 && c.shifts==7 && c.writes==12);
    int total_s=0,total_b=0;
    for (int i=0;i<N;++i) {
        REQUIRE(a[i].id==ids[i] && a[i].start_time==times[i]);
        int sc,bc,st[N],bt[N];
        int si=sequential(original,N,original[i].id,&sc,st);
        int bi=binary(a,N,original[i].id,&bc,bt);
        REQUIRE(si==i && bi>=0 && a[bi].start_time==original[i].start_time);
        REQUIRE(sc==i+1 && bc==expected_binary[i]);
        for (int j=0;j<sc;++j) REQUIRE(st[j]==original[j].id);
        for (int j=0;j<bc;++j) REQUIRE(bt[j]==expected_paths[i][j]);
        total_s+=sc; total_b+=bc;
    }
    REQUIRE(total_s==21 && total_b==14);
    int count, trace[N];
    REQUIRE(binary(a,N,7,&count,trace)==-1);
    REQUIRE(sequential(original,N,7,&count,trace)==-1 && count==N);
    REQUIRE(binary(a,0,7,&count,trace)==-1 && count==0);
    REQUIRE(sequential(a,0,7,&count,trace)==-1 && count==0);
    c=insertion_sort(a,0); REQUIRE(c.comparisons==0 && c.writes==0);
    c=insertion_sort(a,1); REQUIRE(c.comparisons==0 && c.writes==0);
    REQUIRE(binary(a,1,3,&count,trace)==0 && count==1);
    puts("SELF-TEST PASS: identity, counts, traces, missing/empty/single inputs");
    return EXIT_SUCCESS;
}
int main(int argc,char **argv) {
    if (argc==2 && strcmp(argv[1],"--self-test")==0) return self_test();
    if (argc!=1) { fprintf(stderr,"usage: %s [--self-test]\n",argv[0]); return EXIT_FAILURE; }
    Activity a[N]; memcpy(a,original,sizeof a);
    print_records("input",original,N);
    Counts c=insertion_sort(a,N);
    print_records("sorted",a,N);
    printf("comparisons=%d shifts=%d array_writes=%d\n",c.comparisons,c.shifts,c.writes);
    int total_s=0,total_b=0;
    for(int i=0;i<N;++i) {
        int sc,bc,st[N],bt[N];
        int si=sequential(original,N,original[i].id,&sc,st);
        int bi=binary(a,N,original[i].id,&bc,bt);
        if(si<0 || bi<0) return EXIT_FAILURE;
        printf("E%02d sequential=%d binary=%d | ",original[i].id,sc,bc);
        print_trace(st,sc); printf(" | "); print_trace(bt,bc); putchar('\n');
        total_s+=sc; total_b+=bc;
    }
    printf("total sequential=%d binary=%d\n",total_s,total_b);
    return EXIT_SUCCESS;
}
