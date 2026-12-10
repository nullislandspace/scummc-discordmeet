// discordmeet: outside the conference hall
//
// ScummC wants one name per `object` declaration: `object a, b;` is a syntax
// error, so every hotspot gets its own line.

room Outside {
    object doorObj;
    object vendObj;

    script goHallLeft();
    script buyDrink();
}
