if(Mode<.5)return Volume;
if(Mode<1.5)return Scatter;
if(Mode<2.5)return Colour;
if(Mode<3.5)return Shadow;
return max(Final-Shadow,0);
