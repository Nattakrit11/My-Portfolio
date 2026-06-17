package Application;

import Logic.Game.GameLogic;
import gui.*;
import javafx.application.Application;
import javafx.scene.Scene;
import javafx.stage.Stage;
import javafx.application.Platform;

public class Main extends Application {

    public static Stage primaryStage;

    @Override
    public void start(Stage stage) throws Exception {
        primaryStage = stage;

        primaryStage.setResizable(true);
        primaryStage.setTitle("WORLD CARD!");

        primaryStage.setOnCloseRequest(event -> {
            Platform.exit();
            System.exit(0);
        });

        showStartPane();
        primaryStage.show();
    }

    public static void showStartPane() {
        StartPane startPane = new StartPane(() -> showCharacterSelectPane());

        if (primaryStage.getScene() == null) {
            Scene scene = new Scene(startPane, 1280, 750);
            primaryStage.setScene(scene);
        } else {
            primaryStage.getScene().setRoot(startPane);
        }
    }

    public static void showCharacterSelectPane() {
        CharacterSelectPane charPane = new CharacterSelectPane(() -> startGame(), () -> showStartPane());
        primaryStage.getScene().setRoot(charPane);
    }

    public static void startGame() {
        GameLogic.clearInstance();
        RootPane root = new RootPane();
        primaryStage.getScene().setRoot(root);
        GameLogic.newGame();
    }

    public static void main(String[] args) {
        launch(args);
    }

    public void stop() {
        GameLogic.clearInstance();
    }
}