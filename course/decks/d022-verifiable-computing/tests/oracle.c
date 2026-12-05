/* Include the actual teaching implementation, not a duplicate algorithm. */
#define main demo_main
#include "../code/occupancy_demo.c"
#undef main
#include <assert.h>

static void check(const UsageRecord r[], int n, int M, int T)
{
    assert(validate_records(r,n,M,T));
    Event events[2*MAX_RECORDS];
    build_events(r,n,events);
    sort_events(events,2*n);
    Profile a=scan_events(events,2*n,T), b=direct_profile(r,n,T);
    assert(equal_profiles(&a,&b));
    assert(a.n>0 && a.a[0].start==0 && a.a[a.n-1].end==T);
    int area=0, expected_area=0, peak=0;
    for(int i=0;i<n;++i) expected_area+=r[i].end-r[i].start;
    for(int i=0;i<a.n;++i) {
        OccupancySegment s=a.a[i];
        assert(s.start<s.end && s.count>=0 && s.count<=M);
        if(i) assert(a.a[i-1].end==s.start && a.a[i-1].count!=s.count);
        area+=(s.end-s.start)*s.count;
        for(int t=s.start;t<s.end;++t) {
            int distinct=0;
            for(int seat=0;seat<M;++seat) {
                int occupied=0;
                for(int j=0;j<n;++j)
                    if(r[j].seat==seat && r[j].start<=t && t<r[j].end) occupied=1;
                distinct+=occupied;
            }
            assert(s.count==distinct);
            if(distinct>peak) peak=distinct;
        }
    }
    assert(area==expected_area && find_peak(&a)==peak);
}
int main(void)
{
    UsageRecord r[MAX_RECORDS];
    /* Exhaust 3 seats x 4 minute cells. Convert each binary occupancy
       sequence to maximal usage intervals, independently of the sweep. */
    for(unsigned mask=0;mask<4096;++mask) {
        int n=0;
        for(int seat=0;seat<3;++seat) {
            int t=0;
            while(t<4) {
                if(!(mask & (1u<<(seat*4+t)))) {++t;continue;}
                int s=t++;
                while(t<4 && (mask & (1u<<(seat*4+t)))) ++t;
                r[n++]=(UsageRecord){seat,s,t};
            }
        }
        check(r,n,3,4);
    }
    const UsageRecord base[]={{2,15,25},{0,0,20},{3,20,30},{1,5,15}};
    for(int i=0;i<4;++i) for(int j=0;j<4;++j) if(i!=j)
        for(int k=0;k<4;++k) if(k!=i && k!=j)
            for(int l=0;l<4;++l) if(l!=i && l!=j && l!=k) {
                r[0]=base[i];r[1]=base[j];r[2]=base[k];r[3]=base[l];
                check(r,4,4,30);
            }
    const UsageRecord adjacent[]={{0,0,10},{0,10,20}};
    check(adjacent,2,4,30);
    const UsageRecord repeated[]={{0,0,10},{1,5,8},{0,15,25},{2,18,22},{3,18,20}};
    check(repeated,5,4,30);
    const UsageRecord bad[]={{0,0,10},{0,5,15}};
    assert(!validate_records(bad,2,4,30));
    const UsageRecord bad_seat[]={{4,0,1}}, bad_time[]={{0,2,2}},
        bad_start[]={{0,-1,1}}, bad_end[]={{0,0,31}};
    assert(!validate_records(bad_seat,1,4,30));
    assert(!validate_records(bad_time,1,4,30));
    assert(!validate_records(bad_start,1,4,30));
    assert(!validate_records(bad_end,1,4,30));
    assert(!validate_records(NULL,0,0,30));
    assert(!validate_records(NULL,0,4,0));
    assert(!validate_records(NULL,MAX_RECORDS+1,4,30));
    puts("D022: 4122 valid cases and 8 invalid contracts passed");
    return 0;
}
