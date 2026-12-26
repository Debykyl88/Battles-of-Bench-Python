"""The twenty Occurrences and the wishing well: words, odds and what follows.

What follows is a tuple of small steps, such as ("gold", 1.5). ``Trip.apply``
knows every step; gold is counted in won fights and health in percent.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Outcome:
    weight: int
    words: str
    steps: tuple = ()


@dataclass(frozen=True)
class Option:
    label: str
    hint: str
    outcomes: tuple
    # What it asks for: a price in won fights, or that a buff is owned.
    price: float = 0
    buff: bool = False


@dataclass(frozen=True)
class Event:
    key: str
    title: str
    story: tuple
    options: tuple
    # Pages that only another answer leads to are never found in a room.
    hidden: bool = False
    # The only region where it happens, or nothing.
    region: str = ""


def _always(words, *steps):
    return (Outcome(100, words, steps),)


def _odds(*rows):
    return tuple(Outcome(weight, words, steps) for weight, words, *steps in rows)


EVENTS = {event.key: event for event in (
    Event("potions", "Potions? Potions!", (
        "A young entrepreneur comes up to you on the way.",
        "“Hello there! Would you be so kindly interested in our newly released potion?",
        "It's a special kind... but in short, it gives you more strength in combat!",
        "This time, we'll let you have a few samples for free. How about it?”",
    ), (
        Option("“Sure, lemme take a sip from one!”", "You don't know what the potion even does. 50% chance of receiving an ATK bonus. 50% chance of getting poisoned.", _odds(
            (50, "It tastes like victory and old socks. You feel stronger!", ("attack", 15)),
            (50, "It tastes like old socks. Only old socks. You are poisoned.", ("poison", 4)))),
        Option("“I think I'll pass that offer...”", "Walk away with confidence: you managed to beat a scammer! Your energy is restored to maximum at the start of the next battle.",
               _always("You walk away with confidence. You managed to beat a scammer!", ("energy",))),
        Option("“Lemme try all of them at once!”", "How daring... you should be ashamed... or proud of your choice. 20% chance of immediately winning the next battle. 80% chance of immediately losing 99% of your current HP.", _odds(
            (20, "You can hear colours. The next battle is already won. Bosses are not impressed, though.", ("instant",)),
            (80, "You should be ashamed. You are, once you can stand again.", ("nearly",)))),
    )),
    Event("lost", "Lost and Found", (
        "A goblin sits behind a small window in the rock.",
        "“Lost and Found. Please describe the item you lost.”",
        "You have not lost anything.",
    ), (
        Option("“A magnificent weapon. Glowing. Very mine.”", "55%: it's yours. 45%: the clerk has seen your kind before.", _odds(
            (55, "“Glowing... yes, here it is. Sign here.” You sign as somebody else.", ("gear",), ("mind", 4)),
            (45, "“That one belongs to my mother.” You pay a fine and leave quickly.", ("gold", -.8), ("mind", 2)))),
        Option("“A bottle. Greenish. Sentimental value.”", "80%: a potion. 20%: a very long form.", _odds(
            (80, "“They all say that.” You receive one bottle.", ("potion", 1)),
            (20, "You fill in the form for an hour. Your hand hurts.", ("health", -6)))),
        Option("“Nothing. I just saw the window.”", "The truth. It rarely comes up here.",
               _always("The clerk is silent for a while. “First honest one since the flood.” You get the tip jar.", ("gold", .7), ("mind", -5))),
    )),
    Event("bridge", "The Toll Bridge", (
        "A small troll guards a bridge. The bridge is one step long.",
        "The gap below it is about as deep as a soup plate.",
        "“HALT! Who wants to cross my bridge?”",
    ), (
        Option("Pay the toll.", "It costs a little gold. The troll will be delighted.",
               _always("“A CUSTOMER!” The troll throws confetti. Some of it is moss, and healthy.", ("health", 15), ("mind", -4)), price=.4),
        Option("Answer a riddle instead.", "60%: a buff. 40%: the riddle was about the bridge.", _odds(
            (60, "“What is small, brave and has a bridge?” You know this one.", ("buff", 0)),
            (40, "“Wrong! It was ME!” He pushes you. It is a short fall.", ("health", -8)))),
        Option("Step over the gap.", "This will deeply hurt the troll's feelings.",
               _always("You step over it. Behind you, somebody very small starts to cry. You find a coin purse, and no joy in it.", ("gold", .9), ("mind", 7))),
    )),
    Event("mirror", "Mirror, Slightly Late", (
        "Your reflection arrives two seconds after you do.",
        "It is out of breath. It holds out a hand, and then remembers to look friendly.",
    ), (
        Option("Shake hands.", "One random buff turns into another one, at least as rare.",
               _always("Its hand is cold. When you let go, something has changed sides.", ("swap",)), buff=True),
        Option("Wait for it to go first.", "50%: it gets bored and leaves something. 50%: you both wait.", _odds(
            (50, "It sighs, two seconds before you do. A potion stands on the floor.", ("potion", 1)),
            (50, "You wait for quite some time. At least it was restful.", ("health", 10)))),
        Option("Fix your hair and go.", "You look good.", _always("You look good. So does it, shortly afterwards. This helps.", ("attack", 5))),
    )),
    Event("terms", "Terms and Conditions", (
        "A scroll hangs from the ceiling. It has 400 pages, which is unusual for a scroll.",
        "At the bottom there is a dotted line, and a pen on a string.",
    ), (
        Option("Sign without reading.", "Something large will happen. Nobody can say what.", _odds(
            (30, "You have agreed to be excellent.", ("buff", 2), ("mind", 3)),
            (25, "You have agreed to a generous salary.", ("gold", 3), ("mind", 3)),
            (25, "You have agreed to donate health. Some of it. Most of it.", ("health", -35), ("mind", 3)),
            (20, "You have agreed to sponsor the cave.", ("purse", -50), ("mind", 3)))),
        Option("Read all of it.", "Costs 15% health, from boredom. Then you choose what you agree to.",
               _always("Page 212 is about soup. You make it to the end, slightly weaker.", ("health", -15), ("page", "terms_read"))),
        Option("Draw a small duck on the line.", "Legally unclear.", _always("The duck is accepted as a signature. It now owns a share of the cave. You get a potion.", ("potion", 1))),
    )),
    Event("terms_read", "Page 400", ("“The undersigned may choose ONE of the following.”", "You have earned this."), (
        Option("Clause 7: Improvement.", "Two of your buffs rise by one level.", _always("Clause 7 comes into force.", ("improve", 2)), buff=True),
        Option("Clause 12: Compensation.", "Gold worth two and a half fights.", _always("You are compensated.", ("gold", 2.5))),
        Option("Clause 31: Something rare.", "A rare buff.", _always("Clause 31 is stamped, twice.", ("buff", 1))),
    ), hidden=True),
    Event("dragon", "Very Small Dragon", (
        "A dragon the size of a loaf of bread sits on its hoard.",
        "The hoard is one coin.",
        "It breathes fire at you. It is quite warm. It is quite nice, actually.",
    ), (
        Option("Add a coin to the hoard.", "The hoard doubles. So does the dragon's day.",
               _always("It counts them. Twice. Then it warms your hands, and something inside you catches fire, in a good way.", ("buff", 0), ("mind", -5)), price=.5),
        Option("“What a terrifying beast!”", "It has been waiting to hear this.", _always("It puffs itself up to the size of two loaves and blows you a warm, healing breeze.", ("health", 20), ("mind", -2))),
        Option("Take the coin.", "It is one coin.", _odds(
            (50, "It is a very old coin, and worth a lot. The dragon says nothing. That is worse.", ("gold", 2), ("mind", 8)),
            (50, "It bites. It has been practising.", ("health", -18), ("gold", 1), ("mind", 8)))),
    )),
    Event("queue", "The Queue", (
        "Seven skeletons stand in a line in front of a closed door.",
        "One of them turns around. “It moves faster than it looks.”",
        "There is moss on their feet.",
    ), (
        Option("Join the queue.", "It takes a while. You could use the rest.",
               _always("After an hour somebody leaves, and everyone moves up one place. You feel strangely refreshed.", ("health", 22))),
        Option("Jump the queue.", "50%: whatever is behind the door. 50%: tutting.", _odds(
            (50, "Behind the door is a cupboard with a sword-shaped parcel. You are gone before they start tutting.", ("gear",), ("mind", 5)),
            (50, "Seven skeletons tut at once. It goes right through you.", ("health", -14), ("mind", 5)))),
        Option("“What is this queue for?”", "Nobody has ever asked.",
               _always("They look at each other. Then the line falls apart, slowly, and with great relief. Somebody hands you their savings.", ("gold", 1), ("mind", -4))),
    )),
    Event("hugs", "Free Hugs", (
        "A sign says FREE HUGS.",
        "Next to it, a large hairy arm reaches out of a hole in the wall.",
        "There is no further information.",
    ), (
        Option("Accept the hug.", "65%: a good hug. 35%: a very strong hug.", _odds(
            (65, "It is, without a doubt, the best hug of your life.", ("health", 40), ("mind", -3)),
            (35, "Something cracks. It pats your back apologetically.", ("health", -12), ("attack", 8)))),
        Option("Shake its hand.", "Polite, and safer.", _always("A firm handshake. When it lets go, there is something in your palm.", ("gold", .8))),
        Option("Tickle it.", "40%: laughter. 60%: also laughter, but yours stops first.", _odds(
            (40, "The whole wall giggles, and a rare thing falls out.", ("buff", 1)),
            (60, "It is not ticklish. You are.", ("health", -16)))),
    )),
    Event("employee", "Employee of the Month", (
        "A golden frame hangs on the wall. The picture shows you.",
        "Below it: “For outstanding work in Combat Rooms.”",
        "You do not remember an interview.",
    ), (
        Option("Accept the bonus.", "Gold worth one and a half fights. No questions.", _always("There is an envelope behind the frame. It also contains your shift plan.", ("gold", 1.5), ("mind", 6))),
        Option("Ask who hired you.", "50%: an answer. 50%: a promotion.", _odds(
            (50, "“HR,” says a voice from the ceiling. It gives you a rest day, effective immediately.", ("health", 25)),
            (50, "You are promoted. It comes with more responsibility and a buff.", ("buff", 0), ("mind", 2)))),
        Option("Straighten the frame.", "It has been bothering you.", _always("Much better. Something clicks behind the wall, and a buff gets better.", ("improve", 1)), buff=True),
    )),
    Event("box", "Suggestion Box", (
        "A wooden box hangs on the wall. “TELL US HOW WE ARE DOING.”",
        "There is a pencil. It is damp.",
    ), (
        Option("“Too many monsters.”", "It will be read.", _always("The box rattles. “NOTED.” Your energy is full for the next battle, so that you may complain in person.", ("energy",))),
        Option("“Not enough snacks.”", "It will be read.", _always("The box rattles, coughs, and spits out a bottle.", ("potion", 1))),
        Option("“Lovely cave. No notes.”", "It will be read twice.", _odds(
            (70, "The box makes a small, happy sound. Moss grows over your bruises.", ("health", 25), ("mind", -8)),
            (30, "The box does not believe you, but it is touched anyway.", ("gold", .8), ("mind", -5)))),
    )),
    Event("picnic", "Unattended Picnic", (
        "A blanket. A basket. Sandwiches, cut into triangles.",
        "Nobody is here. The tea is still hot.",
    ), (
        Option("Eat.", "75%: delicious. 25%: that was not mayonnaise.", _odds(
            (75, "Delicious. Whoever made these is a better hero than you.", ("health", 30), ("mind", 2)),
            (25, "That was not mayonnaise.", ("poison", 3)))),
        Option("Pack it up for later.", "Two potions' worth of tea.", _always("You leave the blanket. You are not a monster.", ("potion", 2), ("mind", 6))),
        Option("Leave a note.", "“Looks lovely. Did not touch anything.”", _always("When you look back, there is a second note: “Thank you.” And a gift, wrapped in a napkin.", ("buff", 0), ("mind", -6))),
    )),
    Event("choir", "Mushroom Choir", (
        "Twelve mushrooms are rehearsing. They have been stuck on the same bar since the ice age.",
        "They all look at you.",
    ), (
        Option("Conduct them.", "60%: harmony. 40%: a free interpretation.", _odds(
            (60, "They finish the song. You are given a standing ovation, by things that cannot sit.", ("buff", 1)),
            (40, "The bass comes in early and hits you in the ribs.", ("health", -10), ("attack", 5)))),
        Option("Sing along.", "Nobody can hear you out here. Except them.", _always("You are terrible. They love it. Your next battle starts with full energy.", ("energy",), ("health", 8), ("mind", -2))),
        Option("Ask for silence.", "Gold worth one fight, from a grateful neighbour.", _always("The silence is worse. Somebody behind the wall pushes gold through a crack.", ("gold", 1), ("mind", 6))),
    )),
    Event("vending", "Vending Machine", (
        "A machine hums in the corner. It sells one thing, and nobody wrote down which.",
        "There is a dent at the height of a boot. There are many dents at the height of a boot.",
    ), (
        Option("Insert gold.", "60%: something useful. 30%: something very useful. 10%: it says thank you.", _odds(
            (60, "Clonk. A bottle rolls out. It is cold, somehow.", ("potion", 1), ("health", 8)),
            (30, "Clonk. Clonk. Clonk. It gives you everything it had.", ("buff", 1), ("potion", 1)),
            (10, "“THANK YOU,” says the machine. That was all.",)), price=.6),
        Option("Kick it.", "45%: it works. 55%: you find out why the dents stop.", _odds(
            (45, "Several bottles roll out. So does somebody's change.", ("potion", 1), ("gold", 1), ("mind", 5)),
            (55, "It kicks back.", ("health", -15), ("mind", 3)))),
        Option("Wipe the dust off it.", "Nobody ever does.", _always("The lights turn on, one after another. It plays you a little song. You feel ready.", ("energy",), ("mind", -5))),
    )),
    Event("snails", "The Great Snail Race", (
        "Three snails stand at a starting line. A goblin holds a very small flag.",
        "“Place your bets! It will be over by Thursday.”",
    ), (
        Option("Bet on the fast one.", "65%: it wins, and pays a little.", _odds(
            (65, "It wins by an entire hour.", ("gold", 1.7)),
            (35, "It wins the race in the wrong direction.",)), price=.8),
        Option("Bet on the one that is asleep.", "20%: it wins, and pays a lot.", _odds(
            (20, "It rolls downhill in its sleep. The crowd goes wild. The crowd is one goblin.", ("gold", 5)),
            (80, "It has a lovely dream. It does not win.",)), price=.8),
        Option("Cheer for the slow one.", "It has never had a fan before.", _always("It comes last, with tears in all four eyes. It gives you its number. You will wear it with pride.", ("attack", 8), ("mind", -4))),
    )),
    Event("dentist", "Cave Dentist", (
        "A chair, a lamp, and a troll in a white coat.",
        "“You are late,” it says. “Sit. When did you last chew on a rock?”",
    ), (
        Option("Get the full treatment.", "Restores 45% health. Your smile improves, too.", _always("“All thirty-two. Very unusual. Most customers have nine.” You feel wonderful.", ("health", 45)), price=.9),
        Option("Ask for something stronger.", "50%: stronger teeth. 50%: a stronger drill.", _odds(
            (50, "You can now bite through a chain. You will never need to.", ("attack", 14)),
            (50, "You wake up next to the chair.", ("health", -20), ("attack", 6)))),
        Option("“I floss every day.”", "It is a lie. Both of you know.", _odds(
            (50, "It looks at you for a long time. Then it gives you a sticker. You have earned nothing in your life like this sticker.", ("buff", 0), ("mind", 2)),
            (50, "It laughs until it has to sit in the chair itself. You help yourself to the drawer.", ("gold", 1.2), ("mind", 3)))),
    )),
    Event("bell", "A Door With a Bell", (
        "A small door in the rock, a doormat and a brass bell.",
        "The doormat says: GO AWAY. It also says: PLEASE.",
    ), (
        Option("Ring the bell.", "60%: somebody is home. 40%: somebody is home, and was asleep.", _odds(
            (60, "A very old mole opens. “Finally. Your parcel has been here for six years.”", ("gear",)),
            (40, "A slipper hits you with great precision.", ("health", -9), ("gold", .6)))),
        Option("Ring it and run.", "You are a hero. Heroes have done worse.", _odds(
            (70, "You giggle for three rooms. It does you a world of good.", ("health", 25), ("mind", 5)),
            (30, "You run into the wall next to the door.", ("health", -12), ("mind", 5)))),
        Option("Obey the doormat.", "It did say please.", _always("The door opens a crack. “Thank you,” says a voice, and a hand pushes something out. “For being normal.”", ("buff", 0), ("mind", -6))),
    )),
    Event("ghost", "The Hero Before You", (
        "A pale hero floats above a pile of armour.",
        "“I had everything under control,” it says. “Then I skipped a Guard.”",
        "“May I give you some advice? I have so much of it.”",
    ), (
        Option("Listen to all of it.", "It takes a while. One of your buffs rises by one level.", _always("There are slides. You learn a lot, and your legs fall asleep.", ("improve", 1), ("health", -6)), buff=True),
        Option("“Can I have your things?”", "55%: “Take them, I cannot hold anything.” 45%: “Rude.”", _odds(
            (55, "“Well. They would only rust.” It turns around while you search.", ("gear",), ("mind", 3)),
            (45, "It walks through you. Twice. On purpose.", ("health", -17), ("mind", 3)))),
        Option("Tell it who won the war.", "It has been wondering.", _always("“Which war?” You think about it. Neither of you knows. It shakes your hand, and it almost feels like something.", ("health", 18), ("energy",), ("mind", -4))),
    )),
    Event("cat", "Cat", (
        "There is a cat on your map.",
        "Until a moment ago, the map was in your hand.",
    ), (
        Option("Pet the cat.", "80%: purring. 20%: that was one time too many.", _odds(
            (80, "It purrs so deeply that small stones fall from the ceiling. Your bruises fade.", ("health", 28), ("mind", -3)),
            (20, "Thirteen pets. The limit was twelve.", ("health", -10)))),
        Option("Carefully pull out the map.", "50%: you have the map. 50%: you have half of the map.", _odds(
            (50, "Something was hidden under the cat all along.", ("buff", 1), ("mind", 2)),
            (50, "The other half was the interesting one.", ("gold", -.5)))),
        Option("Wait.", "It is not your turn to decide this.", _always("An hour later it gets up, stretches, and leaves you a mouse. The mouse was carrying gold.", ("gold", 1.1), ("mind", -2))),
    )),
    Event("audit", "Surprise Audit", (
        "A skeleton in a tie unfolds a desk in the middle of the room.",
        "“Your adventure shows some irregularities. Where did you get all of this?”",
    ), (
        Option("Pay what it asks.", "Costs 20% of your gold. Everything will be in order, and that has its uses.",
               _always("You receive a stamp, a receipt and a certificate. The certificate is magical.", ("purse", -20), ("buff", 1), ("mind", -3))),
        Option("“From monsters. I hit them.”", "50%: that is deductible. 50%: that is not deductible.", _odds(
            (50, "“Ah. Business expenses.” You are owed money. You did not know you could be owed money.", ("gold", 2)),
            (50, "“And do the monsters know about this?” There is a penalty.", ("purse", -25)))),
        Option("Audit it back.", "Ask for its papers. All of them.", _odds(
            (45, "It has not filed anything since it died. It begs you to take this and say nothing.", ("improve", 1), ("gold", .8), ("mind", 5)),
            (55, "Its papers are in perfect order. You are bored to the bone.", ("health", -14)))),
    )),
    Event("lift", "The Lift", (
        "Two iron doors and one button. A sign: OUT OF ORDER SINCE THE BEGINNING.",
        "Music comes out of the shaft. It is quite good.",
    ), (
        Option("Press the button.", "40%: ding. 60%: also ding, but from above, and getting louder.", _odds(
            (40, "Ding. Inside is everything people have dropped down the shaft in nine hundred years.", ("gold", 1.4), ("potion", 1)),
            (60, "You step aside. Mostly.", ("health", -16), ("gold", .8)))),
        Option("Take the stairs next to it.", "They go up, down, and back here.", _always("You arrive where you started, fitter than ever.", ("attack", 7), ("health", -4))),
        Option("Listen to the music.", "You are not in a hurry.", _always("It never repeats. When it ends, you know something you did not know before.", ("buff", 0), ("health", 6))),
    )),
    Event("ring", "A Ring of Mushrooms", (
        "Eleven mushrooms stand in a perfect circle. There is a gap for a twelfth.",
        "They have all turned to look at you.",
    ), (
        Option("Stand in the gap.", "65%: you belong. 35%: you belong a little too much.", _odds(
            (65, "Nobody says anything. It is the best meeting you have ever been to.", ("improve", 1), ("health", 12), ("mind", 4)),
            (35, "Something grows behind your ear. It takes an hour to talk it out of it.", ("poison", 3), ("buff", 1), ("mind", 4)))),
        Option("Pick one for the road.", "It looks nutritious. It also looks at you.", _odds(
            (55, "It tastes like roast chicken. You decide not to think about it.", ("health", 35), ("mind", 2)),
            (45, "It tastes like regret.", ("poison", 4), ("attack", 9)))),
        Option("Introduce yourself.", "Politeness costs nothing.", _always("They bow, one after the other. It takes some time. Then the ground hands you something.", ("buff", 0), ("mind", -4))),
    ), region="mushrooms"),
    Event("fungus", "Fungus Among Us", (
        "A very tall mushroom blocks the way. It wears a small name tag: “KEVIN”.",
        "“I have been told that I am growing on people,” says Kevin.",
    ), (
        Option("Laugh.", "It has waited a long time for this.", _always("Kevin shakes with joy, and spores rain on everybody. You feel wonderful.", ("health", 20), ("attack", 5), ("mind", -3))),
        Option("“I have heard that one.”", "50%: he has another one. 50%: he is hurt.", _odds(
            (50, "“What do you call a mushroom that buys the drinks?” You both know. He buys the drinks.", ("potion", 2)),
            (50, "Kevin says nothing. He just stands there, and slowly closes his cap.", ("health", -10), ("mind", 6)))),
        Option("Trade jokes for gold.", "Costs gold worth one fight. He knows a collector.", _always("The collector is also Kevin. He has excellent taste.", ("buff", 1)), price=1),
    ), region="mushrooms"),
    Event("pearl", "Rather Large Clam", (
        "A clam as big as a bathtub lies open. Inside, a pearl.",
        "Somebody has written “HONEST CLAM” on the shell.",
    ), (
        Option("Take the pearl.", "55%: it is honest. 45%: it is a clam.", _odds(
            (55, "It lets you. It even nods.", ("gold", 2.2)),
            (45, "Snap. It is very sorry about it afterwards. It still has your glove.", ("health", -18), ("gold", .5)))),
        Option("Give it something for the pearl.", "Costs gold worth half a fight.", _always("The clam counts the coins, closes, and slides a parcel across.", ("buff", 1), ("mind", -3)), price=.5),
        Option("Close it. It must be cold.", "You are not here for the pearls. Are you?", _always("A bubble rises. Inside the bubble, somebody says thank you.", ("health", 24), ("energy",), ("mind", -5))),
    ), region="halls"),
    Event("ferry", "The Ferryman", (
        "A hooded figure waits in a very small boat. The water is up to your knees.",
        "“Two coins,” it says. “I know what it looks like. I have a licence.”",
    ), (
        Option("Pay for the crossing.", "Costs gold worth half a fight. It is eleven steps wide.", _always("The view is lovely. You arrive rested, and he lets you keep the oar.", ("health", 22), ("improve", 1)), price=.5),
        Option("Walk next to the boat.", "It is eleven steps wide.", _odds(
            (60, "He rows beside you in silence. Halfway across, you find something with your foot.", ("gold", 1.3)),
            (40, "The seventh step is much deeper than the sixth.", ("health", -15), ("mind", 3)))),
        Option("Ask for a turn at rowing.", "He has waited four hundred years for that.", _odds(
            (70, "He takes your seat and closes his eyes. He pays the full fare.", ("gold", 1), ("attack", 6), ("mind", -4)),
            (30, "You row into the wall. He laughs so hard that the boat sinks.", ("health", -9), ("buff", 0)))),
    ), region="halls"),
    Event("double", "You, but Shinier", (
        "A crystal wall shows you a better version of yourself. Straighter teeth, better boots.",
        "It taps against the glass from the other side.",
    ), (
        Option("Swap places for a minute.", "What could possibly happen?", _odds(
            (55, "It comes back with new boots and a story. You keep both.", ("improve", 1), ("gold", .8), ("mind", 3)),
            (45, "It comes back with your lunch eaten.", ("health", -14), ("buff", 1), ("mind", 5)))),
        Option("Ask for its boots.", "They really are better.", _odds(
            (60, "It sighs, and pushes them through the glass. Yours were a gift anyway.", ("gear",)),
            (40, "“Get your own,” it says, and draws a moustache on your face.", ("attack", 6)))),
        Option("Compliment its teeth.", "It practised that smile.", _always("It blushes, and the whole wall turns pink. The light does you good.", ("health", 26), ("mind", -4))),
    ), region="vaults"),
    Event("collector", "Museum of Loud Things", (
        "Rows of crystals on small cushions. A sign: PLEASE DO NOT SING.",
        "A tiny guard in a tiny uniform is already looking at you.",
    ), (
        Option("Sing.", "50%: standing ovation. 50%: standing charges.", _odds(
            (50, "Every crystal joins in. The guard wipes away a tear, and then a shelf.", ("buff", 2), ("health", -10), ("mind", 6)),
            (50, "Four hundred years of careful collecting. You offer to pay. The guard accepts.", ("purse", -25), ("mind", 6)))),
        Option("Take the tour.", "Costs gold worth half a fight, and an hour.", _always("“And this one goes PING,” whispers the guard. It is the best one. You may keep a copy.", ("buff", 1), ("mind", -3)), price=.5),
        Option("Walk through on your toes.", "Everybody appreciates that.", _always("The guard salutes. There is a refund for quiet visitors. Nobody has ever claimed it.", ("gold", 1.2), ("mind", -2))),
    ), region="vaults"),
)}
FOUND = tuple(key for key, event in EVENTS.items() if not event.hidden and not event.region)


def local(region):
    """Occurrences that only happen in one region."""
    return tuple(key for key, event in EVENTS.items() if event.region == region) if region else ()


WELL = Event("well", "Wishing well", ("The water is black and very still.", "Somebody has written “NO REFUNDS” on the rim."), (
    Option("Throw in gold.", "Costs gold worth one fight.", _odds(
        (60, "The well hums, and sends something up.", ("buff", 0)),
        (18, "The water glows. Something rare comes up, and it is dry.", ("buff", 1)),
        (7, "The whole room lights up. The well has had a good day.", ("buff", 2)),
        (15, "Splash.",)), price=1),
    Option("Throw in some health.", "Costs 20% health. Do not ask how.", _odds(
        (60, "The well hums, and coins come up.", ("health", -20), ("gold", 1.6)),
        (25, "The well likes you. It returns more than it took.", ("health", -20), ("improve", 1), ("gold", 1)),
        (15, "Splash. That was yours.", ("health", -20)))),
    Option("Throw in a buff.", "Something comes back up. Usually something better.", _odds(
        (62, "It sinks. Something shinier floats up.", ("trade", 1)),
        (23, "It sinks, and two things float up.", ("trade", 0), ("buff", 0)),
        (15, "Splash. The well burps, and pays you out.", ("trade", -1), ("gold", 1.2))), buff=True),
))


def pick(event, option, roll):
    """The outcome a roll from 0 to 1 leads to."""
    outcomes = event.options[option].outcomes
    roll *= sum(outcome.weight for outcome in outcomes)
    for outcome in outcomes:
        roll -= outcome.weight
        if roll < 0:
            return outcome
    return outcomes[-1]
