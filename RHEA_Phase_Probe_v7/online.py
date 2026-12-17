"""Online wire layout on top of the RHEA radius and MPS direction."""
from mps import Chain

class CountedChain(Chain):
    def __init__(self,n,cap):
        super().__init__(n,cap)
        self.svds=0
        self.svd_elements=0

    def split(self,matrix):
        self.svds+=1
        self.svd_elements+=matrix.shape[0]*matrix.shape[1]
        return super().split(matrix)

class Online:
    def __init__(self,n,cap=64):
        self.chain=CountedChain(n,cap)
        self.at=list(range(n))
        self.pos=list(range(n))
        self.virtual=self.moves=self.shifted=self.routes=self.events=0

    def exchange_labels(self,i,j):
        a,b=self.at[i],self.at[j]
        self.at[i],self.at[j]=b,a
        self.pos[a],self.pos[b]=j,i

    def singleton(self,i):
        a=self.chain.a[i]
        return a.shape[0]==a.shape[2]==1

    def move_singleton(self,i,j):
        # Only insert on a rank-one bond. The crossed sites stay in order.
        self.chain.a.insert(j,self.chain.a.pop(i))
        self.at.insert(j,self.at.pop(i))
        for k in range(min(i,j),max(i,j)+1):
            self.pos[self.at[k]]=k
        self.moves+=1
        self.shifted+=abs(i-j)

    def gate(self,name,target,control=None):
        n=len(self.at)
        if not 0<=target<n or name not in ('H','T','Td','CX','SWAP'):
            raise ValueError("invalid gate")
        if name in ('CX','SWAP'):
            if control is None or not 0<=control<n or control==target:
                raise ValueError("invalid second wire")
        elif control is not None:
            raise ValueError("unexpected second wire")
        t=self.pos[target]
        if name=='SWAP':
            self.exchange_labels(t,self.pos[control])
            self.virtual+=1
        elif name=='CX':
            c=self.pos[control]
            if abs(t-c)>1:
                # For two separated singletons both insertion boundaries are unit.
                if self.singleton(t) and self.singleton(c):
                    self.move_singleton(t,c+1 if t>c else c-1)
                else:
                    while abs(t-c)>1:
                        j=t+(1 if c>t else -1)
                        self.chain.gate('SWAP',t,j)
                        self.exchange_labels(t,j)
                        self.routes+=1
                        t=j
            self.chain.gate(name,self.pos[target],self.pos[control])
        else:
            self.chain.gate(name,t)
        if not self.chain.reseal() or self.chain.reseal():
            raise AssertionError("radial event sequence")
        self.chain.drive(5)
        self.events+=1

    def amplitude(self,bits):
        return self.chain.amplitude([bits[q] for q in self.at])

    def stats(self):
        return dict(max_bond=self.chain.max_bond,peak_tensor_entries=self.chain.peak,
                    svds_attempted=self.chain.svds,svd_input_elements=self.chain.svd_elements,
                    virtual_swaps=self.virtual,singleton_moves=self.moves,positions_crossed=self.shifted,
                    tensor_routing_swaps=self.routes,logical_events=self.events)
