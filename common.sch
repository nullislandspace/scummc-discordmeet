// discordmeet: declarations shared by every room.
//
// The ScummC preprocessor has no #ifndef, so include this exactly once per
// .scc file.  Room specific declarations live in <room>.sch.

#include "scenes.sch"

// Panel verbs.  Declared in one contiguous run so saveVerbs()/restoreVerbs()
// can hide and show the whole block at once (see Verbs::setupVerbs()).
verb PickUp, LookAt, TalkTo;
verb Use, Give, WalkTo;

// Engine callbacks that never get a slot on the panel.
verb UsedWith;
verb InventoryObject;
verb Icon, Preposition, SetBoxes;

// The sentence line.
verb SntcLine;

// Inventory slots and their paging arrows.
verb invSlot0 @ 100, invSlot1 @ 101, invSlot2 @ 102;
verb invSlot3 @ 103, invSlot4 @ 104, invSlot5 @ 105;
verb invUp, invDown;
int invOffset;

// Object classes.
//
// Items are recognised by class, never by comparing object ids across rooms:
// an inventory object id is owner relative and only meaningful in the room
// that looks at it.
class Openable, Pickable, Person;
class Laptop, Manual, Drink, Game;

// One marker class per NPC.  A recipient can be reached either as an actor id
// (the player clicked the sprite) or as the room object id (the player clicked
// the hotspot), so identity is tested by class instead of by id.
class RenzeKind, CavacKind, CvjsKind, AnnejanKind;

bit verbsOn, cursorOn;

// Sentence state and the alternative verb the mouse highlights.  These are
// file scope declarations, i.e. ScummC globals: the engine glue in ResRoom and
// the verb panel in Verbs both need them.
int sntcVerb, sntcObjA, sntcObjADesc, sntcObjB, sntcObjBDesc;
char *sntcPrepo;
int selVerb;
int altVerb;
// Set while a verb is waiting for the ego to pick the item up first.
int tryPick;

// actor id -> the object that answers its verbs (set in Actors::setupActors).
int *actorObject;

// Actors.
actor tanja, renze, cavac, cvjs, annejan;

// Rooms.
room Outside;
room HallLeft;
room HallMiddle;
room HallRight;
room CutScene;
room EndRoom;
room InventoryItems;
room Actors;
room Verbs;

room ResRoom {

    chset guiCharset;
    chset textCharset;
    // Bold panel charset, also used for the dialog menus.
    chset verbChset;

    // Declared here, defined in common.scc: ResRoom is locked for the whole
    // game, so its sounds stay loaded in every room.
    sound doorSnd;

    // --- game state ----------------------------------------------------
    //
    // ResRoom is loadRoom()ed *and* lockRoom()ed at startup, so its variables
    // survive every room change.  An ordinary room may unload and lose them.
    int euros;
    int renzeFacts, cavacFacts, cvjsFacts, annejanFacts;
    int stockBeer, stockAlm;

    // Where the ego is dropped when a room is entered, and where it then walks.
    int enterX, enterY, goX, goY;

    bit initedGame, usedAtm, offeredMoney, gaveCavac, gaveAnnejan;
    bit builtEnv, hasGame, justBuilt, published;

    // One bit per Renze topic so an answered topic disappears from his menu.
    bit askedCpu, askedStorage, askedScreen, askedPorts, askedRadio, askedLora;
    bit askedKeys, askedSound, askedBoard, askedSize, askedBattery, askedOpen;
    // One bit per answer from the three developers in the middle screen.
    bit askedGrace, askedSynth, askedScm, askedCvjsLora, askedMesh;
    bit askedQuick, askedNeed, askedGood;

    // --- shared scripts ------------------------------------------------
    script inputHandler(int area, int cmd, int btn);
    script keyboardHandler(int key);
    script inventoryHandler(int obj);
    script setInventoryIcon(int icon, int slot);
    script mouseWatch();
    script showCursor();
    script hideCursor();
    script cutsceneStart(int type);
    script cutsceneEnd(int type);
    script defaultAction(int vrb, int objA, int objB);
    script resetSntc(int vrb);
    script travelSetup(int ex, int ey, int gx, int gy);
    script spendEuros(int amount);
    script showEuros();
    script infoComplete();
    script talkCharset();
    script quit();
}
