package gui;

import Logic.Card.CardColor;
import Logic.Game.GameLogic;
import javafx.geometry.Insets;
import javafx.scene.layout.*;
import javafx.scene.paint.Color;

public class CardField extends StackPane {

    public CardField() {
        super();
        this.setBackground(new Background(new BackgroundFill(Color.WHEAT, CornerRadii.EMPTY, Insets.EMPTY)));
    }

    public void updateTopCard() {
        this.getChildren().clear();
        CardCell topCard = new CardCell(99, GameLogic.getInstance().getTopCard().getCardColor(), GameLogic.getInstance().getTopCard().getCardSymbol());

        if (GameLogic.getInstance().getTopCard().getCardColor().equals(CardColor.RED))
            setBackground(new Background(new BackgroundFill(Color.LIGHTPINK, null, null)));
        else if (GameLogic.getInstance().getTopCard().getCardColor().equals(CardColor.CYAN))
            setBackground(new Background(new BackgroundFill(Color.LIGHTBLUE, null, null)));
        else if (GameLogic.getInstance().getTopCard().getCardColor().equals(CardColor.YELLOW))
            setBackground(new Background(new BackgroundFill(Color.CORNSILK, null, null)));
        else
            setBackground(new Background(new BackgroundFill(Color.WHEAT, null, null)));

        topCard.setDisable(true);
        this.getChildren().add(topCard);
    }
}