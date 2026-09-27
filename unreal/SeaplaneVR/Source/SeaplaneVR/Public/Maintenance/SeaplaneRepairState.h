#pragma once
#include <algorithm>
#include <cmath>

// Small workshop game, deliberately independent of the flight powerplant.
namespace SeaplaneRepair
{
enum class EPart : int { Cowling, Lead, OldPlug, NewPlug, Count };
enum class EBlock { None, Running, Latches, Cowling, Lead, Plug, Occupied, Held, MissingAssembly };
struct FState
{
    bool Installed[4]={true,true,true,false};
    int Holder[4]={-1,-1,-1,-1};
    bool Latched[2]={true,true};
    bool Running=false,Complete=false;
    double Rpm=0,Seconds=0,GoodTestSeconds=0;
    bool HasPlug() const { return Installed[2]||Installed[3]; }
    bool Assembled() const { return Installed[0]&&Installed[1]&&HasPlug()&&Latched[0]&&Latched[1]; }
    bool Hazard() const { return Running||Rpm>20; }
    int HeldBy(int Hand) const { for(int I=0;I<4;++I)if(Holder[I]==Hand)return I;return -1; }
    EBlock CanRemove(int Part) const
    {
        if(Part<0||Part>=4||Holder[Part]>=0)return EBlock::Held;
        if(Hazard())return EBlock::Running;
        if(!Installed[Part])return EBlock::None;
        if(Part==0&&(Latched[0]||Latched[1]))return EBlock::Latches;
        if(Part>0&&Installed[0])return EBlock::Cowling;
        if(Part>=2&&Installed[1])return EBlock::Lead;
        return EBlock::None;
    }
    EBlock CanInstall(int Part) const
    {
        if(Part<0||Part>=4)return EBlock::Held;
        if(Hazard())return EBlock::Running;
        if(Part==0&&(!Installed[1]||!HasPlug()))return EBlock::MissingAssembly;
        if(Part==1&&Installed[0])return EBlock::Cowling;
        if(Part==1&&!HasPlug())return EBlock::Plug;
        if(Part>=2&&Installed[0])return EBlock::Cowling;
        if(Part>=2&&Installed[1])return EBlock::Lead;
        if(Part>=2&&HasPlug())return EBlock::Occupied;
        return EBlock::None;
    }
    EBlock Grab(int Part,int Hand)
    {
        if(Hand<0||Hand>1||HeldBy(Hand)>=0)return EBlock::Held;
        const EBlock Why=CanRemove(Part);if(Why!=EBlock::None)return Why;
        Installed[Part]=false;Holder[Part]=Hand;Complete=false;GoodTestSeconds=0;
        return EBlock::None;
    }
    bool Release(int Hand,bool AtSocket)
    {
        const int Part=HeldBy(Hand);if(Part<0)return false;
        const bool Fit=AtSocket&&CanInstall(Part)==EBlock::None;
        Holder[Part]=-1;Installed[Part]=Fit;return Fit;
    }
    EBlock ToggleLatch(int Index)
    {
        if(Index<0||Index>1)return EBlock::Latches;
        if(Hazard())return EBlock::Running;
        if(!Installed[0])return EBlock::Cowling;
        Latched[Index]=!Latched[Index];GoodTestSeconds=0;return EBlock::None;
    }
    EBlock ToggleTest()
    {
        if(Running){Running=false;return EBlock::None;}
        if(!Assembled()||HeldBy(0)>=0||HeldBy(1)>=0)return EBlock::MissingAssembly;
        Running=true;GoodTestSeconds=0;return EBlock::None;
    }
    void Advance(double Dt)
    {
        if(!std::isfinite(Dt)||Dt<=0)return;
        Dt=std::min(Dt,.1);Seconds+=Dt;
        const double Fault=Installed[2]?1:0;
        const double Target=Running?600-Fault*(45+105*std::pow(.5+.5*std::sin(Seconds*7),8)):0;
        Rpm+=(Target-Rpm)*(1-std::exp(-Dt/(Running?.5:.45)));
        if(Running&&Installed[3]&&Assembled()&&Rpm>570)GoodTestSeconds+=Dt;
        else GoodTestSeconds=0;
        if(GoodTestSeconds>=3)Complete=true;
    }
};
}
