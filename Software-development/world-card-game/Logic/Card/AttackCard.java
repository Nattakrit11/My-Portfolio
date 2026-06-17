package Logic.Card;

import Logic.Game.GameLogic;
import Logic.Player.Player;

public class AttackCard extends BaseCard implements Attackable {
    public AttackCard(CardColor cardColor) {
        super(cardColor, CardSymbol.ATTACK);
    }

    @Override
    public void Attack(Player player) {
        player.setHp(player.getHp() - 4);
    }

    @Override
    public void performEffect() {
        Attack(GameLogic.getInstance().getAllPlayer().get((GameLogic.getInstance().getCurrentPlayer() + 1) % 2));
    }
}
