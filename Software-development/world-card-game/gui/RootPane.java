package gui;

import Application.Main;
import Logic.Game.GameLogic;
import javafx.geometry.Insets;
import javafx.geometry.Pos;
import javafx.scene.control.Button;
import javafx.scene.layout.*;

public class RootPane extends StackPane {
    private static PlayerHandPane playerHandPane;
    private static CardField cardField;
    private static HealthPointPane healthPointPane;

    public RootPane() {
        playerHandPane = new PlayerHandPane();
        cardField = new CardField();
        healthPointPane = new HealthPointPane();

        BorderPane mainLayout = new BorderPane();
        mainLayout.setRight(healthPointPane);
        mainLayout.setCenter(cardField);
        mainLayout.setBottom(playerHandPane);
        healthPointPane.prefWidthProperty().bind(this.widthProperty().divide(4));
        playerHandPane.prefHeightProperty().bind(this.heightProperty().divide(2));

        Button backBtn = new Button("⬅ BACK");
        backBtn.setStyle("-fx-background-color: #ff4757; -fx-text-fill: white; -fx-font-size: 16px; -fx-font-weight: bold; -fx-background-radius: 20; -fx-cursor: hand; -fx-effect: dropshadow(three-pass-box, rgba(0,0,0,0.4), 5, 0, 0, 2);");
        backBtn.setOnMouseEntered(e -> { backBtn.setScaleX(1.1); backBtn.setScaleY(1.1); });
        backBtn.setOnMouseExited(e -> { backBtn.setScaleX(1.0); backBtn.setScaleY(1.0); });
        backBtn.setOnMouseClicked(e -> {
            GameLogic.clearInstance();
            Main.showCharacterSelectPane();
        });
        StackPane.setAlignment(backBtn, Pos.TOP_LEFT);
        StackPane.setMargin(backBtn, new Insets(15));

        this.getChildren().addAll(mainLayout, backBtn);
    }

    public static PlayerHandPane getPlayerHandPane() { return playerHandPane; }
    public static CardField getCardField() { return cardField; }
    public static HealthPointPane getHealthPointPane() { return healthPointPane; }
}