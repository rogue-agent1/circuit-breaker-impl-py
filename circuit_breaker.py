import time
class CircuitBreaker:
    CLOSED,OPEN,HALF_OPEN=0,1,2
    def __init__(self,threshold=3,timeout=5):
        self.threshold=threshold; self.timeout=timeout
        self.state=self.CLOSED; self.failures=0; self.last_failure=0; self.successes=0
    def call(self,fn,*args,**kwargs):
        if self.state==self.OPEN:
            if time.time()-self.last_failure>self.timeout:
                self.state=self.HALF_OPEN
            else: raise Exception("Circuit is OPEN")
        try:
            result=fn(*args,**kwargs)
            self._on_success(); return result
        except Exception as e:
            self._on_failure(); raise
    def _on_success(self):
        self.failures=0
        if self.state==self.HALF_OPEN: self.state=self.CLOSED
    def _on_failure(self):
        self.failures+=1; self.last_failure=time.time()
        if self.failures>=self.threshold: self.state=self.OPEN
    @property
    def state_name(self): return ['CLOSED','OPEN','HALF_OPEN'][self.state]
if __name__=="__main__":
    cb=CircuitBreaker(threshold=3,timeout=0.1)
    assert cb.call(lambda: 42)==42
    for i in range(3):
        try: cb.call(lambda: 1/0)
        except: pass
    assert cb.state_name=='OPEN'
    try: cb.call(lambda: 1)
    except Exception as e: assert 'OPEN' in str(e)
    time.sleep(0.15)
    assert cb.call(lambda: 99)==99
    assert cb.state_name=='CLOSED'
    print(f"Circuit breaker: {cb.state_name}")
    print("All tests passed!")
