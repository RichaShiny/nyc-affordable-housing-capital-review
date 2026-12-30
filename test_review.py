import unittest
from review import read, review, select, total


class ReviewTests(unittest.TestCase):
    def test_policy(self):
        rows = list(map(review, read()))
        for goal, expected in [('homes',(50,312,105)), ('deep',(49,267,153))]:
            chosen = select(rows,50,goal)
            self.assertEqual(tuple(total(chosen,k) for k in ('request_m','homes','deep')),expected)

    def test_screens(self):
        rows = {p['name']:review(p) for p in read()}
        self.assertEqual(len(rows['Birch Landing']['flags']),3)
        self.assertEqual(rows['Willow Terrace']['flags'],['Revisit debt sizing'])
        self.assertEqual(rows['Maple Walk']['flags'],['Obtain equity commitment'])
        self.assertFalse(select(list(rows.values()), 0, 'homes'))

    def test_all_scenarios(self):
        for v in (5,10):
            rows = [review(p,v) for p in read()]
            for budget in (40,50,60):
                for goal in ('deep','homes'):
                    chosen = select(rows,budget,goal)
                    self.assertLessEqual(total(chosen,'request_m'),budget)
                    self.assertFalse(any(p['flags'] for p in chosen))
                    if v == 10:
                        self.assertEqual(total(chosen,'homes'),162)
