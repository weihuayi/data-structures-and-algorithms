/* D024: fixed small undirected simple graph, nonnegative integer weights.
 * S,A,B,C,T correspond to 0..4; source S, target T. For migration P,Q,R,U.
 * -1 means no direct edge, INF means no known path/connection.
 * Matrix BFS, array-scan Dijkstra and Prim; stable edge sort + union-find.
 * This is a teaching demonstration, not a general-purpose graph library.
 */
#include <stdio.h>
#include <stdbool.h>
#include <string.h>
#include <limits.h>

enum { MAXV=5, MAXE=6, INF=INT_MAX/4, NO_EDGE=-1 };
typedef struct { int u,v,w; } Edge;
typedef struct {
    const char *names; int n,m; Edge e[MAXE]; int w[MAXV][MAXV];
} Graph;
typedef struct { int value[MAXV],parent[MAXV],order[MAXV],count; } Search;
typedef struct { Edge e[MAXV-1]; int count,total; } Tree;

static Graph make_graph(const char *mode) {
    Graph g={.names="SABCT",.n=5,.m=6,
        .e={{0,1,6},{1,4,4},{0,2,2},{2,3,2},{3,4,2},{1,3,3}}};
    if (!strcmp(mode,"homework")) g.e[0].w=1;
    if (!strcmp(mode,"kruskal-variant")) {g.e[0].w=1;g.e[5].w=1;}
    if (!strcmp(mode,"closure") || !strcmp(mode,"disconnected")) {
        int count=0;
        for (int i=0;i<g.m;i++) {
            Edge e=g.e[i];
            if ((!strcmp(mode,"closure") && e.u==2 && e.v==3) ||
                (!strcmp(mode,"disconnected") && (e.u==4 || e.v==4))) continue;
            g.e[count++]=e;
        }
        g.m=count;
    }
    if (!strcmp(mode,"migration")) {
        g=(Graph){.names="PQRU",.n=4,.m=5,
            .e={{0,1,5},{1,3,1},{0,2,2},{1,2,1},{2,3,5}}};
    }
    if (!strcmp(mode,"zero")) g.e[0].w=0; /* zero is an edge, not absence */
    for (int u=0;u<g.n;u++)
        for (int v=0;v<g.n;v++) g.w[u][v]=NO_EDGE;
    for (int i=0;i<g.m;i++) {
        Edge e=g.e[i]; g.w[e.u][e.v]=g.w[e.v][e.u]=e.w;
    }
    return g;
}
static Search init_search(int n) {
    Search s={0};
    for(int v=0;v<n;v++) {s.value[v]=INF;s.parent[v]=-1;}
    s.value[0]=0;return s;
}
static Search bfs(const Graph *g) {
    Search s=init_search(g->n);
    int q[MAXV],head=0,tail=0;
    q[tail++]=0;
    while(head<tail) {
        int u=q[head++];s.order[s.count++]=u;
        for(int v=0;v<g->n;v++)
            if(g->w[u][v]!=NO_EDGE && s.value[v]==INF) {
                s.value[v]=s.value[u]+1; /* discovered: enqueue only once */
                s.parent[v]=u;q[tail++]=v;
            }
    }
    return s;
}
static int minimum_unprocessed(int n,const int value[],const bool used[]) {
    int u=-1;
    for(int v=0;v<n;v++)
        if(!used[v] && value[v]!=INF && (u<0 || value[v]<value[u])) u=v;
    return u; /* ascending scan: ties use smaller index */
}
static Search dijkstra(const Graph *g) {
    Search s=init_search(g->n); bool confirmed[MAXV]={false};
    for(int i=0;i<g->n;i++) {
        int u=minimum_unprocessed(g->n,s.value,confirmed);
        if(u<0) break; /* remaining vertices unreachable */
        confirmed[u]=true;s.order[s.count++]=u;
        for(int v=0;v<g->n;v++) {
            if(confirmed[v] || g->w[u][v]==NO_EDGE) continue;
            int candidate=s.value[u]+g->w[u][v]; /* bounded fixed weights */
            if(candidate<s.value[v]) {s.value[v]=candidate;s.parent[v]=u;}
        }
    }
    return s;
}
static Tree prim(const Graph *g) {
    int key[MAXV],parent[MAXV];bool included[MAXV]={false};
    Tree t={0};
    for(int v=0;v<g->n;v++) {key[v]=INF;parent[v]=-1;}
    key[0]=0; /* root convention, not an edge */
    for(int i=0;i<g->n;i++) {
        int u=minimum_unprocessed(g->n,key,included);
        if(u<0) break; /* disconnected: no spanning tree */
        included[u]=true;
        if(parent[u]>=0) {
            t.e[t.count++]=(Edge){parent[u],u,key[u]};
            t.total+=key[u];
        }
        for(int v=0;v<g->n;v++) {
            if(included[v] || g->w[u][v]==NO_EDGE) continue;
            int candidate=g->w[u][v]; /* one crossing edge, NOT path sum */
            if(candidate<key[v]) {key[v]=candidate;parent[v]=u;}
        }
    }
    return t;
}
static int find(int p[],int x) {
    if(p[x]!=x) p[x]=find(p,p[x]);
    return p[x];
}
static Tree kruskal(const Graph *g) {
    Edge ordered[MAXE];int parent[MAXV],rank[MAXV]={0};
    Tree t={0};
    for(int i=0;i<g->n;i++) parent[i]=i;
    for(int i=0;i<g->m;i++) ordered[i]=g->e[i];
    /* Stable insertion sort: same weight preserves original input order.
       O(m*m) comparisons worst case in this demo, not optimized sorting. */
    for(int i=1;i<g->m;i++) {
        Edge e=ordered[i];int j=i;
        while(j>0 && ordered[j-1].w>e.w) {ordered[j]=ordered[j-1];j--;}
        ordered[j]=e;
    }
    for(int i=0;i<g->m && t.count<g->n-1;i++) {
        Edge e=ordered[i];int a=find(parent,e.u),b=find(parent,e.v);
        if(a==b) {
            printf("Kruskal reject: %c-%c(%d)\n",g->names[e.u],g->names[e.v],e.w);
            continue;
        }
        if(rank[a]<rank[b]) parent[a]=b;
        else {parent[b]=a;if(rank[a]==rank[b]) rank[a]++;}
        t.e[t.count++]=e;t.total+=e.w;
    }
    return t;
}
static void print_search(const Graph *g,const char *name,Search s,const char *unit) {
    int target=g->n-1;
    printf("%s order:",name);
    for(int i=0;i<s.count;i++) printf(" %c",g->names[s.order[i]]);
    printf("\n%s values:",name);
    for(int i=0;i<g->n;i++) {
        if(s.value[i]==INF) printf(" %c=INF",g->names[i]);
        else printf(" %c=%d",g->names[i],s.value[i]);
    }
    printf("\n%s parents:",name);
    for(int i=0;i<g->n;i++) printf(" %c=%c",g->names[i],s.parent[i]<0?'-':g->names[s.parent[i]]);
    printf("\n%s path: ",name);
    if(s.value[target]==INF) {puts("unreachable");return;}
    int reverse[MAXV],count=0;
    for(int v=target;v>=0;v=s.parent[v]) reverse[count++]=v;
    for(int i=count-1;i>=0;i--) printf("%c%s",g->names[reverse[i]],i?"-":"");
    printf("; %s=%d\n",unit,s.value[target]);
}
static void print_tree(const Graph *g,const char *name,Tree t) {
    printf("%s edges:",name);
    for(int i=0;i<t.count;i++)
        printf(" %c-%c(%d)",g->names[t.e[i].u],g->names[t.e[i].v],t.e[i].w);
    if(t.count==g->n-1) printf("; total_cost=%d\n",t.total);
    else printf("; no spanning tree (partial selection cost=%d)\n",t.total);
}
int main(int argc,char **argv) {
    const char *modes[]={"base","homework","closure","disconnected","kruskal-variant","migration","zero"};
    bool valid=false;
    if(argc==2) for(size_t i=0;i<sizeof modes/sizeof modes[0];i++)
        if(!strcmp(argv[1],modes[i])) valid=true;
    if(!valid) {
        fprintf(stderr,"Usage: graph_demo base|homework|closure|disconnected|kruskal-variant|migration|zero\n");
        return 2;
    }
    Graph g=make_graph(argv[1]);
    printf("Mode: %s; vertices: ",argv[1]);
    for(int i=0;i<g.n;i++) printf("%c=%d%s",g.names[i],i,i+1==g.n?"\n":", ");
    puts("Undirected edges: same numbers, independent travel minutes / construction cost units");
    printf("Edges:");
    for(int i=0;i<g.m;i++) printf(" %c-%c(%d)",g.names[g.e[i].u],g.names[g.e[i].v],g.e[i].w);
    puts("");
    print_search(&g,"BFS",bfs(&g),"roads");
    print_search(&g,"Dijkstra",dijkstra(&g),"minutes");
    print_tree(&g,"Prim",prim(&g));
    Tree k=kruskal(&g);print_tree(&g,"Kruskal",k);
    return 0;
}
