package Logic.Card;

import Logic.Game.GameLogic;
import Logic.Player.Player;

public class SpecialCard extends BaseCard implements Attackable, Healable {
    public SpecialCard(CardColor cardColor) {
        super(cardColor, CardSymbol.SPECIAL);
    }

    @Override
    public void Attack(Player player) {
        player.setHp(player.getHp() - 2);
    }

    @Override
    public void Heal(Player player) {
        player.setHp(player.getHp() + 5);
    }

    @Override
    public void performEffect() {
        BaseCard topCard = GameLogic.getInstance().getTopCard();
        Player currentPlayer = GameLogic.getInstance().getAllPlayer().get(GameLogic.getInstance().getCurrentPlayer());
        Player opponentPlayer = GameLogic.getInstance().getAllPlayer().get((GameLogic.getInstance().getCurrentPlayer() + 1) % 2);

        /* perform effect if topCardColor has same color as this card
         1.RED = increase attack to 6
         2.CYAN = attack 2 --> skip opponent player's turn
         3.YELLOW = heal 5 to current player and decrese attackt to 0
         4.TopCard has different color = attack 2
         */
        if (this.getCardColor().equals(topCard.getCardColor())) {
            if (topCard.getCardColor().equals(CardColor.RED)) {
                for (int i = 0; i < 3; i++) {
                    Attack(opponentPlayer);
                }
            } else if (topCard.getCardColor().equals(CardColor.CYAN)) {
                Attack(opponentPlayer);
                GameLogic.getInstance().goToNextPlayer();
            } else if (topCard.getCardColor().equals(CardColor.YELLOW)) {
                Heal(currentPlayer);
            }
        } else {
            Attack(opponentPlayer);
        }
    }

    //check if 2 cards have same color
    /*
    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (o == null) return false;
        if (o.getClass() != this.getClass()) return false;

        BaseCard other = (BaseCard) o;
        if (!this.getCardColor().equals(other.getCardColor())) return false;
        return true;
    }

     */
}
