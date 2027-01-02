# The world, and what happened before the story

Status: in the game since 0.34.0 (2 January 2027). The beginning is `js/intro.js`, the memories are `js/kept/tales.js`, the tower is `js/kept/tower.js`.

## The world in eleven pictures

There used to be a sun. Ten **Sunkeepers** looked after it, and said it was alive. One night a king climbed the long stair to the place where it slept, and took it. It was too much for one pair of hands, and broke in ten. It has been night for twenty years. In the city they say that *somebody* stole it, and look at the palace, and change the subject (so the heroes do not know it was the king until chapter 6; the player does).

- **Light is money.** Whoever cannot pay is visited, and loses what light they have left.
- **Beasts** hunt anything that shines. Nobody has ever asked them why. (Chapter 2 asks.)
- **Sparks.** The sun did not only break in ten. Sparks came down all night like rain, and a few landed in somebody. **A spark gives you one thing, and it takes another.** Nobody is asked first. That is why some people have powers.
- **The sum.** The Sunkeepers worked out how long a world can live without its sun: twenty-one winters. This is the twentieth.

| Who | What the spark gave | What it took |
| --- | --- | --- |
| Tess | Lightning comes when she calls | All sound on her left side. That is why she shouts |
| Neve | Water freezes where she is going to be | She has not felt the cold since, and does not notice that others do |
| Bram | Fire, out of his own hands | He thinks that he is only looking after it. He cannot leave |
| Iva | Everything that hurts her turns to glass, and obeys her | It does not go away by being swept up |
| Soot | A little light of its own, the colour of toast | The place at the end of the row |
| Vera | Nothing. The falcon is older than the night: her mother made it, out of ten minutes of real sun | |
| Nim | Nothing. Light leans towards her, and nobody can say why (chapter 9) | |

## The memories

Six stages each, alone, with no energy cost and a copy of the hero at the end. They open when nothing in them gives the story away. The people in them have no faces: one thing about them is all that is remembered (`tools/ink/memories.py`).

They **know about each other**, and nobody in them does:

- Neve's 4 and Iva's 5 are the same night. Neve thinks it was luck that the guards turned round. Iva had paid for it.
- Neve's 5 and Iva's 6 are the same evening. Neve thinks that Iva is happy without her, because she is smiling.
- Nim counts her money into two piles in her own memory, and Soot is under the bed in Soot's.
- Bram says that his fire has never been out. The player has seen that it was, and who lit it again.
- Hal never gave Tess a ten. That is why she is so happy when Nim does (2-4).
- Ilse Harrow marked ten to eight on the wall. In chapter 5, the voice in the pipe does not ask what time it is, and that is how Vera knows.

Also true: everything in them fits the lines of chapters 1 to 4. Whoever changes one should read the other.

## The Unfinished Tower

Umber began it in the week after the sun went, and stopped. What lies on every fifth floor says what it was for: a place for his little girl, with black windows, where she could be near the sky. Two chairs at the top. Nobody in the story works it out. It remembers everybody who has climbed it, which is why people turn up in it who ought to be elsewhere.

## Sunstones and jars

Crumbs of the sun that set hard where they fell. Nim takes them for jars of fireflies. The odds are on the page, exactly as they are in the rules (`S.JARS` in `js/kept/tower.js`); there is a hero in every twentieth jar at the latest. An event is one line there (`event`). They cannot be bought yet.
