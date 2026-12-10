// discordmeet: question menus (the "ask about" lists)
//
// A menu is a set of verb slots holding strings.  Callers add one entry per
// topic, skip the ones already asked by adding an empty entry, so the index of
// a topic never moves and the answer switch() stays readable.
//
// Mouse: click an entry, or click the ^ / v arrows to page.  Keyboard: '1'..'4'
// pick a visible entry, '-' and '=' page up/down, Escape ends the conversation
// (it selects the last entry, which every menu treats as "goodbye").

char *dialogList;
int numDialog,numActiveDialog,dialogOffset,selectedSentence;
int dialogColor, dialogHiColor;

verb dialogVerb0 @ 110, dialogVerb1 @ 111;
verb dialogVerb2 @ 112, dialogVerb3 @ 113;
verb dialogUp, dialogDown;

// Four lines of 11 px fit between the sentence line and the bottom of the
// panel; 20 topics is more than any character here ever offers at once.
#define MAX_DIALOG_LINES    4
#define MAX_DIALOG_SENTENCE 20

// A #define body is the whole rest of the line, comments included, so nothing
// may follow the value.
#define DIALOG_X   86
// The baked logo occupies x 4 .. 80 of the panel.
#define DIALOG_Y   145
#define DIALOG_DX  72
// Paging arrows.
#define DIALOG_LH  11

// Keyboard shortcuts for a menu.  '.' is taken by VAR_TALKSTOP_KEY and the verb
// keys by the verb panel, so these are the free ASCII codes: '-' page up,
// '=' page down, Escape ends the conversation.  A #define body is the whole
// rest of the line, so the values carry no trailing comment.
#define DIALOG_KEY_UP    45
#define DIALOG_KEY_DOWN  61
#define DIALOG_KEY_ESC   27

room Dialog {
    // Reset the dialog list
    script dialogClear(int kill);
    // Add an entry to the dialog list
    script dialogAdd(char* str);
    // Remove an entry, if kill is not zero undim the string too
    script dialogRemove(int idx, int kill);
    // Index in dialogList of the slot-th *visible* entry, -1 if there is none
    script dialogEntry(int slot);
    // Index of the last non-empty entry, -1 for an empty list
    script dialogLast();
    // Menu key handling: 1 when the key was ours, 0 to pass it on
    script dialogKey(int key);
    // Start a dialog
    script dialogStart(int color, int hiColor);
    // Hide the dialog verbs
    script dialogHide();
    // End a dialog
    script dialogEnd();
}
