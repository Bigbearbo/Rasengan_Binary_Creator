# -*- coding: utf-8 -*-
import json, os, re, sys, time, random
sys.path.insert(0, '__internal__/ai-call')
import 免費AI池 as pool
HERE = os.path.dirname(os.path.abspath(__file__))
MM = 'minimaxai/minimax-m3.1-flash'
邊界 = [('合計含扣掉', "The question asks 'in total' / 'altogether', but one of the quantities in the story is something given away, eaten, lost or subtracted (so naive summing of all numbers is wrong)."), ('別人的剩下', 'The question asks how many are LEFT, but for a different person than the one who did most of the actions (e.g. A gives to B; ask how many B has left after B uses some).'), ('兩群重疊', 'Two groups overlap (some people/items are counted in both), the question asks how many in total or how many in only one group.'), ('each與per', "Uses 'each' or 'per' (each child gets 3, $4 per pound) and the question asks a total, so multiplication is needed, not just addition."), ('if假設', "The question is hypothetical: 'If she buys 2 more, how many will she have?' or 'If each box holds 6, how many boxes are needed?'."), ('同名不同主', "Two different people own the same kind of item (both have marbles), the question asks only ONE person's count, or the difference between them."), ('時間單位混', 'Mixes time units (minutes and hours, days and weeks) and asks a total time or a rate total.'), ('找錢', 'Someone pays with a bill for several items at unit prices and the question asks how much change they get back.'), ('差多少', "The question asks 'how many more' or 'how many fewer' one person has than another after some events."), ('合計三人以上', 'Three or four people each have amounts defined relative to each other (twice, 5 more, half), the question asks how many they have altogether.'), ('剩下比例', 'Someone uses a fraction or percent of their items and the question asks how many are left.'), ('平均', "The question asks for an average or 'how many each' after sharing equally."), ('花了多少', 'The question asks how much money was SPENT in total (not left).'), ('存錢目標', 'Someone saves money toward a goal; the question asks how much more they need to save.'), ('同物不同單位', 'Same item measured in different containers (boxes of 12 and loose ones); question asks total individual items.')]
格式 = 'Card format (one fact per line, lowercase names, singular nouns; each line ends with the English sentence in quotes and #sentence-number):\nhave(owner, item, number, time). time is start / end / now / left / - . A fact with no time uses -.\ngive(giver, receiver, item, number).  buy(buyer, item, number).  price(item, number).  spend(person, dollar, number, what).\nchange(person, item, signed number) for gains/losses (eat 3 → change(tom, apple, -3)).\nrate(owner, item, number, per-unit) for "3 per hour".  pay(person, bill, number, dollar) for paying with a bill.\nDerived quantities reference other facts with ? : have(leo, apple, add(have(mia, apple, ?, -), 5), -).  Operators: add, sub, mul, div.\nCommon-sense facts get their own line ending with #常識 : have(hour, minute, 60, -) #常識\nThe LAST line is ask(...) and only states WHAT is asked, never how to compute it:\n  ask(have(-, apple, ?, -)). "How many apples do they have in total?" #3      (no single owner → owner -)\n  ask(have(tom, dollar, ?, left)). "How much money does Tom have left?" #4\n  ask(change(yanna, dollar, ?)). "How much change does she get back?" #3\nExample:\nProblem: Mia has 12 apples. Leo has 5 more apples than Mia. How many apples do they have in total?\nCard:\nhave(mia, apple, 12, -). "Mia has 12 apples." #1\nhave(leo, apple, add(have(mia, apple, ?, -), 5), -). "Leo has 5 more apples than Mia." #2\nask(have(-, apple, ?, -)). "How many apples do they have in total?" #3\nAnswer: 29'

def 出():
    out = os.path.join(HERE, '原題.jsonl')
    done = set()
    if os.path.exists(out):
        for l in open(out, encoding='utf-8'):
            if l.strip():
                done.add(json.loads(l)['題號'].rsplit('-', 1)[0])
    n = 0
    for 名, 說明 in 邊界:
        if 名 in done:
            continue
        p = f'Write 10 NEW, original grade-school math word problems (2-4 sentences, small whole numbers, answer is a positive whole number).\nTarget edge case: {說明}\nVary names, items and numbers; do not copy any known benchmark problem.\n\n{格式}\n\nReturn ONLY a JSON array of 10 objects: {{"problem": str, "answer": number, "card": [str, ...]}}. No markdown.'
        for 試 in range(3):
            try:
                t = pool.ask('nvidia', p, model=MM, max_tokens=6000, timeout=240, no_think=True)
                m = re.search('\\[.*\\]', t, re.S)
                arr = json.loads(m.group(0))
                break
            except Exception as e:
                print(名, '重試', 試, type(e).__name__, flush=True)
                time.sleep(random.uniform(5, 12))
        else:
            continue
        with open(out, 'a', encoding='utf-8') as f:
            for i, x in enumerate(arr):
                if isinstance(x, dict) and x.get('problem') and x.get('card'):
                    f.write(json.dumps({'題號': f'{名}-{i:02d}', '邊界': 名, '題': x['problem'], '答': x.get('answer'), '卡': x['card']}, ensure_ascii=False) + '\n')
                    n += 1
        print(名, len(arr), flush=True)
        time.sleep(random.uniform(4, 8))
    print('出題完成', n)

def 盲算():
    src = [json.loads(l) for l in open(os.path.join(HERE, '原題.jsonl'), encoding='utf-8') if l.strip()]
    out = os.path.join(HERE, '盲算.jsonl')
    done = set()
    if os.path.exists(out):
        done = {json.loads(l)['題號'] for l in open(out, encoding='utf-8') if l.strip()}
    todo = [x for x in src if x['題號'] not in done]
    for i in range(0, len(todo), 10):
        批 = todo[i:i + 10]
        p = 'Solve each math word problem. Return ONLY a JSON object mapping the id to the final numeric answer, e.g. {"a": 12}.\n\n' + '\n'.join((f"id {x['題號']}: {x['題']}" for x in 批))
        for 試 in range(3):
            try:
                t = pool.ask('groq', p, max_tokens=4000, timeout=120)
                m = re.search('\\{.*\\}', t, re.S)
                d = json.loads(m.group(0))
                break
            except Exception as e:
                print('盲算重試', 試, type(e).__name__, flush=True)
                time.sleep(random.uniform(5, 12))
        else:
            continue
        with open(out, 'a', encoding='utf-8') as f:
            for x in 批:
                f.write(json.dumps({'題號': x['題號'], 'groq': d.get(x['題號'])}, ensure_ascii=False) + '\n')
        print('盲算', i + len(批), flush=True)
        time.sleep(random.uniform(4, 8))
if __name__ == '__main__':
    {'出': 出, '盲算': 盲算}[sys.argv[1]]()
