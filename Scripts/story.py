"""The stolen bench: who says what, and where the story goes on. No screen code.

A finished chapter is the "story" counter of the player. Bjorn's parents died
in a bear attack, which he never fails to mention; "bears" counts how often.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Line:
    who: str
    text: str
    bear: bool = False
    # What the hero can answer: (words, reply of the same speaker).
    answers: tuple = ()
    # What happens on the stage with this line.
    act: str = ""


@dataclass(frozen=True)
class Chapter:
    title: str
    place: str
    lines: tuple
    # A feat that has to happen before this chapter begins.
    needs: str = ""
    amount: int = 1
    # Another stage than the usual one of this place.
    scene: str = ""


NAMES = {"surveyor": "The surveyor", "mossy": "Mossy", "smith": "The smith", "snag": "Snag", "bjorn": "Bjorn", "keeper": "The gravekeeper", "chief": "The Warchief", "knight": "The Black Knight", "dragon": "The dragon", "elder": "The Elder"}


def _says(who, text, *answers, act=""):
    return Line(who, text, answers=answers, act=act)


def _bear(text):
    return Line("bjorn", text, True)


CHAPTERS = (
    Chapter("The missing bench", "Newfair", (
        _says("smith", "Morning, {name}. Don't sit down."),
        _says("smith", "I mean it. You can't. The bench is gone."),
        _says("smith", "THE bench. The one this whole village is fond of. Somebody carried it off in the night."),
        _says("smith", "All they left is four dents in the grass. I have been standing next to them for an hour."),
        _says("smith", "My knees are not what they were, {name}. This is serious."),
        _says("smith", "When something vanishes around here, the goblins know about it. Usually because they have it."),
        _says("smith", "Climb the watchtower, find the Goblin Woods, and have a station built. I would come along, but I would have to sit down."),
    )),
    Chapter("Never furniture", "Goblin Woods", (
        _says("snag", "Welcome, welcome! Nothing here is stolen. Why, is something missing?"),
        _says("snag", "A BENCH? We are insulted. We take shoes. Hats. One ladder. Never furniture."),
        _says("snag", "Furniture is heavy. We have standards, and very short arms."),
        _bear("Excuse me. Did somebody say 'bear arms'?"),
        _says("snag", "Nobody said that, Bjorn."),
        _bear("That bear had very long arms. My parents mentioned it. Briefly."),
        _says("snag", "This is Bjorn. He is waiting for a train. He has been waiting since spring."),
        _bear("My parents were no match for that bear. I couldn't bear it."),
        _says("snag", "We know, Bjorn."),
        _bear("It was a picnic. The bear brought nothing."),
        _says("snag", "The bench! We never took it. But we did sell the wheelbarrow it left on. Look, a receipt!"),
        _says("snag", "'One wheelbarrow, squeaky. Deliver to Barrow Field.' It is all in the name, really."),
        _says("snag", "Poor village, though. A whole bench, gone in one night. That's horrific."),
        _bear("You know, it was also horrific when my parents..."),
        _says("snag", "WE KNOW, BJORN."),
        _bear("...went camping."),
        _bear("I will come along to Barrow Field. I like quiet places. Fewer bears."),
        _says("snag", "Take him. Please. He scares the customers."),
    )),
    Chapter("A very good shovel", "Barrow Field", (
        _says("keeper", "Good evening. Please keep your voices down. Everybody here is resting."),
        _bear("Lovely place. My parents never got a stone. The bear kept the picnic blanket, too."),
        _says("keeper", "My condolences. Was it an illness?"),
        _bear("It was a bear."),
        _says("keeper", "I see. And you are called...?"),
        _says("bjorn", "Bjorn."),
        _says("keeper", "...Does he know what that means?"),
        _says("bjorn", "Know what?"),
        _says("keeper", "Never mind. You are here about a bench. Oak. Four legs. Very comfortable."),
        _says("keeper", "It came by wheelbarrow, without an owner. I could not bear to leave it in the rain."),
        _bear("That is what I said! 'I could not bear it.' The bear could."),
        _says("keeper", "...Quite. I swapped the bench for a very good shovel. One must think of the business."),
        _says("keeper", "The buyer was someone large. Grey, mossy, polite. It left for the Troll Caves with the bench under one arm."),
        _bear("Large? Did it have fur? Did it roar? Did it ask about a picnic?"),
        _says("keeper", "It said 'thank you'."),
        _bear("Then it wasn't him. He never said thank you."),
        _says("keeper", "The railway does not reach the caves yet. The surveyors went in last week. We heard them say 'Oh'."),
        _says("keeper", "Until then, my market is open. Old things for other old things. Do look under the cloth."),
    )),
    Chapter("Oh", "Troll Caves", (
        _says("surveyor", "Mind your head, {name}. And your feet. And the middle."),
        _says("surveyor", "We measured these caves last week. Then we measured them again. Different caves."),
        _says("surveyor", "So we wrote 'Oh' on the map. It is the only part we are sure about."),
        _bear("Is that a cave? Bears live in caves. My parents found that out."),
        _says("surveyor", "No bears here. Only trolls, and doors that move at night."),
        _bear("The camping brochure said 'no bears', too."),
        _says("surveyor", "The big mossy one lives at the bottom. He walked past us with a bench under his arm. He said 'excuse me'."),
        _says("surveyor", "The signs tell you how deep a trip goes. A short one is enough to meet him."),
        _bear("I will wait out here, in the open, next to the food. Like my parents."),
    )),
    Chapter("Boom, creak, boom", "Troll Caves", (
        _says("mossy", "Hello again, {name}. So sorry about the fight. I get nervous when people visit."),
        _says("mossy", "The bench? Oh. Oh dear. I gave a very good shovel for it. It was the nicest thing I ever sat on."),
        _says("mossy", "Then it creaked, and I was so worried that I stood for a week."),
        _bear("You are large, and you live in a cave. I have to ask. Did you ever meet my parents?"),
        _says("mossy", "I don't think so. What do they do?"),
        _bear("Not much, since the bear."),
        _says("mossy", "Oh no. That must be so hard to bear."),
        _says("bjorn", "...Nobody has ever put it that well."),
        _says("mossy", "The orcs came by, very sad. Their war drum had nothing to stand on. So I sold them the bench."),
        _says("mossy", "They pay in drumsticks. When the wind is right, you can hear it from here. Boom. Creak. Boom."),
        _bear("That creak. Our tent made that creak. Shortly before the bear did."),
        _says("mossy", "It is in the Orc Steppe now. The railway does not go there yet. The surveyors are looking for a quiet spot."),
        _says("mossy", "Do come back. It will be me at the bottom, or somebody worse. We take turns."),
    ), "boss:Mossy"),
    Chapter("Boom, boom, boom", "Orc Steppe", (
        _says("chief", "HALT. Who comes to the camp of the... oh. A visitor. We never get visitors."),
        _says("chief", "Listen. Boom. Boom. Boom. Do you hear what is missing?"),
        _bear("The creak. The creak is missing."),
        _says("chief", "The creak is missing! It was the best part. The bench is gone, and now it is only noise."),
        _says("chief", "Where is it? Hmm. We only tell that to somebody who can hold a camp. This camp. Against us."),
        _says("chief", "Nothing personal. It is Tuesday. On Tuesdays we attack the camp."),
        _bear("My parents had a camp. It was attacked once. Once was enough."),
        _says("chief", "By orcs?"),
        _bear("By a bear."),
        _says("chief", "...We have rules against that. You can say no to a wave. You can prepare. There is soup."),
        _bear("The bear had no rules. It did have the soup."),
        _says("chief", "Hold on until you can plant a flag, {name}. Then we talk. Mind the drum. It helps whoever listens."),
    )),
    Chapter("Standing very still", "Orc Steppe", (
        _says("chief", "A flag! In OUR camp! That is the rudest thing I ever saw. Well done, {name}."),
        _says("chief", "So, the bench. We lost it. In a bet."),
        _says("chief", "There is a knight in the Black Keep. We bet that he could not stand still for a whole day."),
        _says("chief", "He had already been doing it for a hundred years. Nobody told us."),
        _bear("Standing still. That is what you should do with a bear. My parents read that. In the leaflet. Afterwards."),
        _says("chief", "How do you read a leaflet afterwards?"),
        _bear("I read it to them. At the funeral."),
        _says("chief", "...Does somebody have a tissue? No, I am fine. It is the onions. In the soup."),
        _says("chief", "He carried the bench away himself, and said something in rhyme. We were too sad to listen."),
        _says("chief", "Go and see him. You can finish our waves first. We are only halfway through Tuesday."),
    ), "steppe_flags"),
    Chapter("An ode to visitors", "Black Keep", (
        _says("knight", "Who knocks upon my ancient door? I had it painted. Mind the floor."),
        _says("knight", "A guest! At last! O happy day! I wrote an ode. It starts this way:"),
        _says("knight", "O visitor, O friend unknown, I stood a hundred years alone..."),
        _bear("My parents stood alone, too. Then they were not alone. That was the problem."),
        _says("knight", "O tragic tale! What was it, where? What beast could..."),
        _bear("A bear."),
        _says("knight", "...A bear! It rhymes with there, and chair, despair, beware, and thinning hair!"),
        _bear("And underwear. It took that, too."),
        _says("knight", "My friend, your grief is pure and deep. It fills four pages. May I keep...?"),
        _says("bjorn", "...Yes. They would have liked that. They liked short poems better."),
        _says("knight", "The bench? I'll tell you what befell, but first, a duel! It suits me well."),
        _says("knight", "We fight as equals, you and I. Swear vows upon the board nearby. Yield when you like. I will not cry."),
    )),
    Chapter("A duel, technically", "Black Keep", (
        _says("knight", "You won! I'll speak in prose. It is quicker, and I am out of breath."),
        _says("knight", "I sat on that bench for one evening. The first time I sat in a hundred years. I wept a little. It creaked a little."),
        _says("knight", "Then I took it up to Dragon Peak and challenged the dragon to a duel. The bench was the prize."),
        _says("bjorn", "Why?"),
        _says("knight", "I was in a very good mood."),
        _says("knight", "I fought for three days. With honour. The dragon slept. On the third day it turned over, onto the bench. So I lost."),
        _says("knight", "I don't think it noticed the duel. When I left, it said 'close the window'."),
        _bear("At least it said something. The bear only said 'hrmf'. We still discuss what it meant."),
        _says("knight", "The bench is up there, {name}. Under a dragon. The railway has not dared to measure the slope yet."),
        _bear("Are there bears on Dragon Peak?"),
        _says("knight", "There were."),
        _says("bjorn", "...I like this dragon."),
    ), "keep_wins"),
    Chapter("Close the window", "Dragon Peak", (
        _says("surveyor", "Shh. Whisper, please, {name}. It is asleep."),
        _says("surveyor", "We built this station with rubber hammers. It took a while."),
        _bear("My parents whispered, too. The bear had excellent hearing."),
        _says("surveyor", "A little quieter, sir. Please."),
        _bear("Those were their words exactly."),
        _says("surveyor", "Every step up there makes noise. We wrote down how much. The meter is exact. We are very proud of the meter."),
        _says("surveyor", "At a hundred, it wakes up. Nobody has measured what happens then. Not twice."),
        _says("bjorn", "And this is the dragon with no bears left on its mountain?"),
        _says("surveyor", "...So we hear."),
        _says("bjorn", "I baked it a cake."),
        _says("surveyor", "The bench is at the very top. So is the dragon. Go gently. And if you can reach the window, do close it."),
        _bear("I will wait in the open, next to the food. No. Wait. We tried that."),
    )),
    Chapter("A good neighbour", "Dragon Peak", (
        _says("dragon", "OH. IT WAS YOU. I FELT SOMETHING TICKLE. GOOD MORNING."),
        _says("dragon", "I AM A LIGHT SLEEPER. THERE IS A DRAFT. DID ANYBODY CLOSE THE WINDOW?"),
        _says("bjorn", "I did. Just now. It has a little hook."),
        _says("dragon", "...NOBODY EVER DID THAT FOR ME."),
        _says("dragon", "THE BENCH? A LOVELY BENCH. TOO SMALL. I LAY ON IT, AND ALSO ON EVERYTHING AROUND IT."),
        _says("dragon", "THE ELDER ASKED FOR IT BACK. HE SENT A BIRD. IT WAS A VERY STRONG BIRD."),
        _says("bjorn", "Excuse me. There used to be bears here."),
        _says("dragon", "ONE BEAR. IT CAME FOR MY BREAKFAST. THEN IT WAS MY BREAKFAST."),
        _bear("This bear. Did it smell of picnic?"),
        _says("dragon", "NOW THAT YOU SAY IT. AND IT WORE A BLANKET. RED AND WHITE."),
        _says("bjorn", "..."),
        _says("dragon", "I KEPT IT. IT WARMS ONE TOE. DO YOU WANT IT BACK?"),
        _says("bjorn", "No. Keep it. It looks warm."),
        _bear("{name}. That was the bear. That was the whole bear."),
        _says("dragon", "YOU LOOK LIKE SOMEBODY WHO NEEDS BREAKFAST. THE OTHER KIND."),
        _says("bjorn", "I have been waiting for a train since spring. I think it was this one. I will stay for a bit."),
        _says("bjorn", "I could build a house. At the foot of the path. A small one, with windows."),
        _says("dragon", "WINDOWS THAT CLOSE?"),
        _says("bjorn", "Every single one."),
        _says("dragon", "THE RUINS ARE BEHIND MY MOUNTAIN, {name}. GREET THE OLD ONE. SPEAK SLOWLY."),
    ), "dragon_wins", scene="Nest"),
    Chapter("The first bench", "Elder Ruins", (
        _says("elder", "Ah. {name}. You are early. Or I am late. It is usually one of the two."),
        _says("elder", "I know who you are. The trees talk. The dragon shouts. And a bird brought me a bench."),
        _says("elder", "I will not keep it from you. I would only like to see you think first."),
        _says("elder", "Everybody who came for it ran, or fought, or rhymed. Nobody stopped to look at anything."),
        _says("elder", "So I built machines worth looking at. They are old, and easily confused by haste. We have that in common."),
        _says("elder", "Turn something. Look. Turn something else. There is no clock in this room. It got bored and left."),
        _says("elder", "Come back to me when five of them hum again. I will be here. That is rather the problem."),
    )),
    Chapter("Everybody sat down once", "Elder Ruins", (
        _says("elder", "Five of them hum. I had forgotten the tune. Thank you, {name}."),
        _says("elder", "You came a long way for it. Tell me, what do you think it is?",
              ("A bench.", "Correct. You would be surprised how few people get that right."),
              ("Something magic.", "The knight thought so, too. He wept on it for an evening. It was only a bench. That was why."),
              ("Stolen property.", "Four times, and once by wheelbarrow. It never seemed to mind.")),
        _says("elder", "It is the oldest thing in the land. I made it when the world was new, and there was nowhere to sit."),
        _says("elder", "Everybody who had it sat down once, felt better, and passed it on. Now why would they do that?",
              ("Because they felt better.", "Yes. That is all it does. It is very hard to improve."),
              ("Because it creaks.", "It does. It is old, and it says so. I find that brave."),
              ("Because they lost a bet.", "That, too. Orcs are terrible at bets.")),
        _says("elder", "I have sat on this floor for four thousand years. It is a hard floor. The bench was always somewhere else."),
        _says("elder", "Yesterday I sat on it. For one minute. It creaked, and I felt better. So now it is my turn to pass it on."),
        _says("elder", "A bench belongs where people come past. Will you do one thing for me when it is home?",
              ("Of course.", "You did not ask what it is. I like that. It is also how one gets into trouble."),
              ("Is it another machine?", "No. Well. A very simple one. It has no moving parts, if you do it right."),
              ("Will it take long?", "As long as you like. That is the whole trick.")),
        _says("elder", "Sit down on it, {name}. And do not save anybody for a moment."),
        _says("elder", "It is too heavy for one. I sent word to some friends of yours. They are already arguing about who holds which leg."),
    ), "machines", 5),
    Chapter("Sit down, {name}", "Newfair", (
        _says("smith", "{name}! There is a crowd coming up the hill, and they are carrying... no. It can't be."),
        _says("mossy", "Excuse us. Mind the flowers. Oh dear. Those were the flowers.", act="bench"),
        _says("snag", "Left! My left! Now write this down: goblins BROUGHT something. It has never happened before."),
        _says("keeper", "I have my shovel here, in case the dents need work. They do not. It fits perfectly."),
        _says("chief", "We took turns carrying it. We also took turns dropping it. The creak is still in there. I checked. Twice."),
        _says("knight", "I held one leg, I held it high, I wept a bit, and so did I. ...It was a very long way."),
        _says("dragon", "I LIT THE WAY. I AM SORRY ABOUT THE HEDGE."),
        _says("smith", "It has scratches, a burn, and it smells of soup. It never looked better."),
        _says("smith", "I have not sat down since you left, {name}. It did not seem right."),
        _says("chief", "Then SIT, small smith! SIT!"),
        _says("smith", "...Ahhh.", act="sit"),
        _says("smith", "That. That is what was missing. It was exactly this."),
        _says("keeper", "How peaceful. And nobody had to be buried."),
        _says("mossy", "Will you all come and visit me? There is soup. The orcs taught me."),
        _says("smith", "Up you get, old knees. That will do for today.", act="rise"),
        _says("smith", "You walked the whole way for this. It is your turn."),
        _says("snag", "Go on. Sit down, {name}."),
    ), scene="Homecoming"),
)
BEARS = sum(line.bear for chapter in CHAPTERS for line in chapter.lines)


def reached(player):
    """How many chapters the player has seen."""
    return min(len(CHAPTERS), (getattr(player, "feats", None) or {}).get("story", 0))


def waiting(player, place):
    """The chapter that begins at this place now, or None."""
    index = reached(player)
    if index >= len(CHAPTERS) or CHAPTERS[index].place != place:
        return None
    chapter = CHAPTERS[index]
    return chapter if not chapter.needs or (getattr(player, "feats", None) or {}).get(chapter.needs, 0) >= chapter.amount else None


def over(player):
    """Whether the bench is back in Newfair."""
    return reached(player) >= len(CHAPTERS)


def next_place(player):
    """Where the story goes on, or None when there is nothing more yet."""
    index = reached(player)
    return CHAPTERS[index].place if index < len(CHAPTERS) else None


# What the two neighbours say when somebody knocks, one line after the other.
NEIGHBOURS = (
    "Bjorn: “Mind the step. The step is also new. The house is mostly steps.”", "The dragon, from above: “IS IT THE POST?”",
    "Bjorn: “We play cards on Thursdays. It wins. It also eats the cards.”", "The dragon: “HE SNORES. I HAVE NEVER BEEN SO HAPPY.”",
    "Bjorn: “I built the chimney first. Then I needed something to put under it.”", "The dragon: “HE CLOSED THE WINDOW. NOBODY EVER CLOSED THE WINDOW.”",
    "Bjorn: “It lights the stove from up there. We have replaced the roof only twice.”", "The dragon: “TELL HIM THE SOUP IS READY. HE WILL HEAR IT FROM YOU.”",
    "Bjorn: “I knitted it a second sock. Two more, and one foot is done.”", "The dragon: “I SLEPT FOR A HUNDRED YEARS. NOW THERE IS BREAKFAST.”",
    "Bjorn: “The surveyors say the house leans. I say the mountain does.”", "The dragon: “WE ARE READING A BOOK TOGETHER. I TURN THE PAGES. THERE ARE FEWER PAGES NOW.”",
    "Bjorn: “Every evening it asks how my day was. I tell it. That takes a minute.”", "The dragon: “HE WAVED AT A GOAT TODAY. HE IS DOING WELL.”",
    "Bjorn: “There is always tea. It is always very hot.”", "The dragon: “COME BY AGAIN. QUIETLY. OR NOT. WE ARE UP ANYWAY.”",
)
HOME_CHAPTER = 11  # Bjorn has moved in once this chapter is over


def moved_in(player):
    return (getattr(player, "feats", None) or {}).get("story", 0) >= HOME_CHAPTER


def neighbour(player):
    """The next thing one of the neighbours says. Saving it may fail; then it is said again."""
    from Scripts.achievements import record_feat

    line = NEIGHBOURS[(getattr(player, "feats", None) or {}).get("knocks", 0) % len(NEIGHBOURS)]
    before = player.feats
    try:
        record_feat(player, knocks=1)
        player.save()
    except OSError:
        player.feats = before
    return line


def finish(player, chapter, heard):
    """Remember a chapter and the bears in the lines that were heard, then save."""
    from Scripts.achievements import record_feat

    before = player.feats
    try:
        player.feats = {**(before or {}), "story": CHAPTERS.index(chapter) + 1}
        bears = sum(line.bear for line in chapter.lines[:heard])
        if bears:
            record_feat(player, bears=bears)
        player.save()
    except OSError:
        player.feats = before
        raise
