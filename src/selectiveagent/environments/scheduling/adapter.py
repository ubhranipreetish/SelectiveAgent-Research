from selectiveagent.core.contracts import Observation


class Adapter:
    tool = 'reschedule'
    values = ('10:00 UTC', '11:00 UTC')

    def observe(self, targets, evidence, slot):
        return Observation('Move the requested review meeting to the confirmed time.',
                           self.tool, targets, self.values, evidence, slot)
