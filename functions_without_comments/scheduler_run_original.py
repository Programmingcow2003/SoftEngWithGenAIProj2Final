def run(self, blocking=True):
        

        

        with self._lock:
            q = self._queue
            delayfunc = self.delayfunc
            timefunc = self.timefunc
            pop = heapq.heappop
            while q:
                time, priority, action, argument, kwargs = checked_event = q[0]
                now = timefunc()
                if now < time:
                    if not blocking:
                        return
                    delayfunc(time - now)
                else:
                    event = pop(q)
                    if event is checked_event:
                        action(*argument, **kwargs)
                        delayfunc(0) 
                    else:
                        heapq.heappush(q, event)
