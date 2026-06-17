package Logic.Card;

import Logic.Game.GameLogic;
import Logic.Player.Player;

public class HealCard extends BaseCard implements Healable {
    public HealCard(CardColor cardColor) {
        super(cardColor, CardSymbol.HEALING);
    }

    @Override
    public void Heal(Player player) {
        player.setHp(player.getHp() + 3);
    }

    @Override
    public void performEffect() {
        Heal(GameLogic.getInstance().getAllPlayer().get(GameLogic.getInstance().getCurrentPlayer()));
    }
}
