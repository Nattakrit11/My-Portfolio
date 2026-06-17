package Logic.Card;

import Logic.Player.Player;

public abstract class BaseCard {
    private CardColor cardColor;
    private CardSymbol cardSymbol;


    //----------------------
    public BaseCard(CardColor cardColor, CardSymbol cardSymbol) {
        setCardColor(cardColor);
        setCardSymbol(cardSymbol);
    }
    //----------------------

    public abstract void performEffect();

    //----------------------
    public CardColor getCardColor() {
        return this.cardColor;
    }

    public void setCardColor(CardColor color) {
        this.cardColor = color;
    }

    public CardSymbol getCardSymbol() {
        return this.cardSymbol;
    }

    public void setCardSymbol(CardSymbol cardSymbol) {
        this.cardSymbol = cardSymbol;
    }


}
