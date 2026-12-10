// discordmeet: middle screen of the conference hall, the three developers

room HallMiddle {
    object cavacObj;
    object cvjsObj;
    object annejanObj;
    object exitLeft;
    object exitRight;

    // Called from the drink objects in InventoryItems: the room removes the
    // drink, because setObjectOwner() would kill the caller otherwise.
    script acceptBeer(int item);
    script acceptAlmZudler(int item);

    script talkCavac();
    script talkCvjs();
    script talkAnnejan();

    script goHallLeft();
    script goHallRight();
}
