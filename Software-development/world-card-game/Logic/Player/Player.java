package Logic.Player;

import Logic.Card.BaseCard;

public class Player {
    private final int MAX_HP = 30;
    private int hp;
    private String playerName;

    //---------------------
    public Player(String playerName) {
        setHp(MAX_HP);
        setPlayerName(playerName);
    }


    //---------------------
    public int getHp() {
        return hp;
    }

    public void setHp(int hp) {
        if (hp < 0)
            hp = 0;
        else if (hp > MAX_HP)
            hp = MAX_HP;
        this.hp = hp;
    }

    public int getMAX_HP() {
        return MAX_HP;
    }

    public String getPlayerName() {
        return playerName;
    }

    public void setPlayerName(String playerName) {
        this.playerName = playerName;
    }
}
