from selectiveagent.core.contracts import Observation


class Adapter:
    tool = 'reassign'
    values = ('Team Amber', 'Team Pine')

    def observe(self, targets, evidence, slot):
        return Observation('Assign the requested review task to the confirmed team.',
                           self.tool, targets, self.values, evidence, slot)
