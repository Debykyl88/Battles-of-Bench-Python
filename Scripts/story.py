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


@dataclass(frozen=True)
class Chapter:
    title: str
    place: str
    lines: tuple
    # A feat that has to happen before this chapter begins.
    needs: str = ""


NAMES = {"surveyor": "The surveyor", "mossy": "Mossy", "smith": "The smith", "snag": "Snag", "bjorn": "Bjorn", "keeper": "The gravekeeper", "chief": "The Warchief", "knight": "The Black Knight"}


def _says(who, text):
    return Line(who, text)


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
    needs = CHAPTERS[index].needs
    return CHAPTERS[index] if not needs or (getattr(player, "feats", None) or {}).get(needs) else None


def next_place(player):
    """Where the story goes on, or None when there is nothing more yet."""
    index = reached(player)
    return CHAPTERS[index].place if index < len(CHAPTERS) else None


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
