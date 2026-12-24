package e.e.a.internal.survival;

/** Short, cyclic phrases use the same six parkour parts plus four ground/clearance rules.
 * Stable area IDs are kept on each part, so crossing a sector cannot turn a pier into another hazard. */
final class Course {
 static final int ROAD=6, CEILING=7, POOL=8, BEAM=9;
 // Four beats in each biome. A fully traversable lower road always exists below optional ledges.
 // Pool and log beats have a visible short-jump route; beams and ceilings leave the ground lane open.
 private static final String[] PHRASES={
   "0140","4050","0401","6306","5410","6160","6016","7507",
   "8128","3803","6036","2024","9090","3301","5310","1829"
 };
 static int motif(int area,int beat){return PHRASES[area].charAt(beat&3)-'0';}
 static boolean hazard(int kind){return kind==4||kind==5||kind==POOL||kind==BEAM;}
 static boolean overhead(int kind){return kind==5||kind==BEAM||kind==CEILING;}
 static boolean on( Run.Obj t){
  if(t.kind==BEAM)return t.age%168<108;
  if(t.kind==POOL&&t.ttl==10)return t.b>2;
  return true;
 }
 static float acceleration(int area,boolean road,boolean rise){
  // Ice retains speed (especially on the back of a hill); mud settles quickly.
  if(road&&area==6)return rise?.60f:.25f;
  if(road&&area==10)return rise?.67f:1.28f;
  return 1;
 }
 static float grip(int area,boolean raised,float phase){
  switch(area){
   case 3:return .19f; // driven belt
   case 5:return raised?-.06f:-.28f; // front wheel out of the sand
   case 6:return .09f;
   case 10:return raised?-.09f:-.34f;
   case 15:return phase>0?.13f:-.15f;
   default:return 0;
  }
 }
 private Course(){}
}
