package gui;

import Logic.Card.BaseCard;
import Logic.Card.CardColor;
import Logic.Card.CardSymbol;
import Logic.Game.GameLogic;
import javafx.event.EventHandler;
import javafx.geometry.Insets;
import javafx.scene.Cursor;
import javafx.scene.canvas.GraphicsContext;
import javafx.scene.image.Image;
import javafx.scene.input.MouseEvent;
import javafx.scene.layout.*;
import javafx.scene.media.AudioClip;
import javafx.scene.paint.Color;
import javafx.scene.shape.Rectangle;
import javafx.scene.text.Font;
import javafx.scene.text.FontSmoothingType;
import javafx.scene.text.Text;
import javafx.scene.canvas.Canvas;
import javafx.scene.canvas.GraphicsContext;

import java.awt.*;

public class CardCell extends StackPane {
    private int index;
    private Image attackRed;
    private Image attackCyan;
    private Image attackYellow;
    private Image healRed;
    private Image healYellow;
    private Image healCyan;
    private Image specialRed;
    private Image specialCyan;
    private Image specialYellow;
    private boolean isSet;

    public CardCell(int index, CardColor color, CardSymbol symbol) {
        super();
        setMaxSize(195, 273);
        setPrefSize(195, 273);
        if (!isSet) setAllCard();
        Image cardImage = null;
        if (color.equals(CardColor.RED)) {
            if (symbol.equals(CardSymbol.ATTACK)) cardImage = attackRed;
            else if (symbol.equals(CardSymbol.HEALING)) cardImage = healRed;
            else if (symbol.equals(CardSymbol.SPECIAL)) cardImage = specialRed;
        } else if (color.equals(CardColor.CYAN)) {
            if (symbol.equals(CardSymbol.ATTACK)) cardImage = attackCyan;
            else if (symbol.equals(CardSymbol.HEALING)) cardImage = healCyan;
            else if (symbol.equals(CardSymbol.SPECIAL)) cardImage = specialCyan;
        } else if (color.equals(CardColor.YELLOW)) {
            if (symbol.equals(CardSymbol.ATTACK)) cardImage = attackYellow;
            else if (symbol.equals(CardSymbol.HEALING)) cardImage = healYellow;
            else if (symbol.equals(CardSymbol.SPECIAL)) cardImage = specialYellow;
        }
        this.index = index;
        setCursor(Cursor.HAND);
        setBackground(new Background(new BackgroundImage(cardImage, null, null, null, new BackgroundSize(195, 273, true, true, true, true))));

        this.setOnMouseClicked(new EventHandler<MouseEvent>() {
            @Override
            public void handle(MouseEvent mouseEvent) {
                if (GameLogic.getInstance().getCurrentPlayer() == 0) {
//                    AudioClip clickedSound = new AudioClip(ClassLoader.getSystemResource("audio/useCard_sound.WAV").toString());
//                    clickedSound.setVolume(1);
//                    clickedSound.play();
                    int indx = getIndex();
                    BaseCard Card = GameLogic.getInstance().getCurrentPlayerHand().get(indx);
                    GameLogic.getInstance().getCurrentPlayerHand().remove(indx);
                    Card.performEffect();
                    GameLogic.getInstance().setTopCard(Card);
                    RootPane.getPlayerHandPane().updatePlayerHand();
                    RootPane.getCardField().updateTopCard();

                    GameLogic.getInstance().setPlayed(true);
                }

            }
        });
    }

    public int getIndex() {
        return this.index;
    }

    public void setAllCard() {
        attackRed = new Image(ClassLoader.getSystemResource("card/Attack/RED.png").toString());
        healRed = new Image(ClassLoader.getSystemResource("card/Heal/RED.png").toString());
        specialRed = new Image(ClassLoader.getSystemResource("card/Special/RED.png").toString());

        attackCyan = new Image(ClassLoader.getSystemResource("card/Attack/CYAN.png").toString());
        healCyan = new Image(ClassLoader.getSystemResource("card/Heal/CYAN.png").toString());
        specialCyan = new Image(ClassLoader.getSystemResource("card/Special/CYAN.png").toString());

        attackYellow = new Image(ClassLoader.getSystemResource("card/Attack/YELLOW.png").toString());
        healYellow = new Image(ClassLoader.getSystemResource("card/Heal/YELLOW.png").toString());
        specialYellow = new Image(ClassLoader.getSystemResource("card/Special/YELLOW.png").toString());
        isSet = true;
    }
}
