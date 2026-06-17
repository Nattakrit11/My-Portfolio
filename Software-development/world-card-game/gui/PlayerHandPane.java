package gui;

import Application.Main;
import javafx.scene.layout.Region;
import javafx.scene.layout.Priority;

import Logic.Card.BaseCard;
import Logic.Game.GameLogic;
import javafx.geometry.Insets;
import javafx.geometry.Pos;
import javafx.scene.control.Button;
import javafx.scene.image.Image;
import javafx.scene.layout.*;

import java.util.ArrayList;

public class PlayerHandPane extends HBox {
    private ArrayList<CardCell> allCells = new ArrayList<>(3);
    private Button newGameButton = new Button("Restart");

    public PlayerHandPane() {
        super();
        setPadding(new Insets(17));
        setAlignment(Pos.BASELINE_LEFT);
        setSpacing(10);
        Image backgroundImage = GameConfig.playerHandBg;
        BackgroundSize backgroundSize = new BackgroundSize(
                BackgroundSize.AUTO, BackgroundSize.AUTO,
                false, false, false, true);
        setBackground(new Background(new BackgroundImage(backgroundImage, null, null, null, backgroundSize)));
    }

    public ArrayList<CardCell> getAllCells() {
        return allCells;
    }

    public void updatePlayerHand() {
        allCells.clear();
        this.getChildren().clear();

        Region startSpacer = new Region();
        HBox.setHgrow(startSpacer, Priority.ALWAYS);
        this.getChildren().add(startSpacer);

        for (int i = 0; i < GameLogic.getInstance().getPlayerHand(0).size(); i++) {
            BaseCard card = GameLogic.getInstance().getPlayerHand(0).get(i);
            allCells.add(new CardCell(i, card.getCardColor(), card.getCardSymbol()));
            this.getChildren().add(allCells.get(i));

            Region spacer = new Region();
            HBox.setHgrow(spacer, Priority.ALWAYS);
            this.getChildren().add(spacer);
        }

    }

    public void setToRestart() {
        getChildren().clear();
        setAlignment(Pos.CENTER);
        setSpacing(40);


        newGameButton.setText("Restart");
        newGameButton.setPrefSize(350, 80);
        newGameButton.setStyle(
                "-fx-background-color: linear-gradient(to right, #00c6ff, #0072ff); " +
                        "-fx-text-fill: white; " +
                        "-fx-font-size: 30px; " +
                        "-fx-font-weight: bold; " +
                        "-fx-background-radius: 40; " +
                        "-fx-cursor: hand; " +
                        "-fx-effect: dropshadow(three-pass-box, rgba(0,0,0,0.5), 10, 0, 0, 5);"
        );

        newGameButton.setOnMouseEntered(e -> { newGameButton.setScaleX(1.05); newGameButton.setScaleY(1.05); });
        newGameButton.setOnMouseExited(e -> { newGameButton.setScaleX(1.0); newGameButton.setScaleY(1.0); });

        newGameButton.setOnMouseClicked(mouseEvent -> {
            newGameButton.setScaleX(1.0);
            newGameButton.setScaleY(1.0);
            setAlignment(Pos.BASELINE_LEFT);
            GameLogic.newGame();
        });


        Button titleButton = new Button("Title");
        titleButton.setPrefSize(350, 80);
        titleButton.setStyle(
                "-fx-background-color: linear-gradient(to right, #ff758c, #ff7eb3); " +
                        "-fx-text-fill: white; " +
                        "-fx-font-size: 30px; " +
                        "-fx-font-weight: bold; " +
                        "-fx-background-radius: 40; " +
                        "-fx-cursor: hand; " +
                        "-fx-effect: dropshadow(three-pass-box, rgba(0,0,0,0.5), 10, 0, 0, 5);"
        );

        titleButton.setOnMouseEntered(e -> { titleButton.setScaleX(1.05); titleButton.setScaleY(1.05); });
        titleButton.setOnMouseExited(e -> { titleButton.setScaleX(1.0); titleButton.setScaleY(1.0); });

        titleButton.setOnMouseClicked(mouseEvent -> {
            Main.showStartPane();
        });

        getChildren().addAll(newGameButton, titleButton);
    }
}
