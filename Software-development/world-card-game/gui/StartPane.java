package gui;

import javafx.application.Platform;
import javafx.geometry.Pos;
import javafx.scene.control.Button;
import javafx.scene.control.Label;
import javafx.scene.image.Image;
import javafx.scene.layout.*;
import javafx.scene.paint.Color;

public class StartPane extends StackPane {

    private final String BUTTON_STYLE =
            "-fx-background-color: linear-gradient(to right, #4facfe, #00f2fe); " +
                    "-fx-text-fill: white; " +
                    "-fx-font-size: 30px; " +
                    "-fx-font-weight: bold; " +
                    "-fx-background-radius: 40; " +
                    "-fx-cursor: hand; " +
                    "-fx-effect: dropshadow(three-pass-box, rgba(0,0,0,0.4), 10, 0, 0, 5);";

    public StartPane(Runnable onStartClick) {
        Image bgImg = new Image(ClassLoader.getSystemResource("picture/pjsk_bg/bg_unite01.png").toString());
        setBackground(new Background(new BackgroundImage(bgImg, null, null, null, new BackgroundSize(1.0, 1.0, true, true, false, false))));

        VBox menuBox = new VBox(25);
        menuBox.setAlignment(Pos.CENTER);

        Label title = new Label("WORLD CARD!");
        title.setStyle("-fx-text-fill: white; -fx-font-size: 70px; -fx-font-weight: bold; -fx-effect: dropshadow(gaussian, rgba(0,0,0,0.8), 10, 0.5, 2, 2);");

        Button startBtn = new Button("START GAME");
        startBtn.setPrefSize(350, 80);
        startBtn.setStyle(BUTTON_STYLE);
        addHoverEffect(startBtn);
        startBtn.setOnMouseClicked(e -> onStartClick.run());

        Button exitBtn = new Button("EXIT");
        exitBtn.setPrefSize(350, 80);
        exitBtn.setStyle("-fx-background-color: linear-gradient(to right, #ff758c, #ff7eb3); -fx-text-fill: white; -fx-font-size: 30px; -fx-font-weight: bold; -fx-background-radius: 40; -fx-cursor: hand; -fx-effect: dropshadow(three-pass-box, rgba(0,0,0,0.4), 10, 0, 0, 5);");
        addHoverEffect(exitBtn);
        exitBtn.setOnMouseClicked(e -> {
            javafx.application.Platform.exit();
            System.exit(0);
        });

        menuBox.getChildren().addAll(title, startBtn, exitBtn);
        getChildren().add(menuBox);
    }

    private void addHoverEffect(Button btn) {
        btn.setOnMouseEntered(e -> { btn.setScaleX(1.05); btn.setScaleY(1.05); });
        btn.setOnMouseExited(e -> { btn.setScaleX(1.0); btn.setScaleY(1.0); });
    }
}