package gui;

import Logic.Game.GameLogic;
import javafx.geometry.Pos;
import javafx.scene.control.ProgressBar;
import javafx.scene.image.Image;
import javafx.scene.image.ImageView;
import javafx.scene.layout.*;
import javafx.scene.paint.Color;
import javafx.scene.text.Font;
import javafx.scene.text.FontPosture;
import javafx.scene.text.FontWeight;
import javafx.scene.text.Text;
import javafx.scene.effect.DropShadow;

public class HealthPointPane extends VBox {
    private Image playerImage;
    private Image enemyImage;
    private Image winImage;
    private Image loseImage;

    private ProgressBar playerHPBar;
    private ProgressBar enemyHPBar;

    public HealthPointPane() {
        super();
        this.setSpacing(15);
        this.setAlignment(Pos.CENTER);

        this.setStyle("-fx-background-color: #2f3640; -fx-border-color: #1e272e; -fx-border-width: 0 5 0 0; -fx-padding: 10;");

        playerImage = GameConfig.playerIcon;
        enemyImage = new Image(ClassLoader.getSystemResource("picture/bot.png").toString());
        winImage = new Image(ClassLoader.getSystemResource("picture/win.png").toString());
        loseImage = new Image(ClassLoader.getSystemResource("picture/lose.png").toString());

        enemyHPBar = new ProgressBar(1.0);
        enemyHPBar.setPrefSize(200, 25);
        enemyHPBar.setStyle("-fx-accent: #ff4757; -fx-control-inner-background: rgba(0,0,0,0.6);");

        playerHPBar = new ProgressBar(1.0);
        playerHPBar.setPrefSize(200, 25);
        playerHPBar.setStyle("-fx-accent: #2ed573; -fx-control-inner-background: rgba(0,0,0,0.6);");
    }

    public void updateHP(int playerHP, int enemyHP) {
        this.getChildren().clear();

        DropShadow textShadow = new DropShadow(5, Color.BLACK);

        double maxPlayerHP = GameLogic.getInstance().getAllPlayer().get(0).getMAX_HP();
        double maxEnemyHP = GameLogic.getInstance().getAllPlayer().get(1).getMAX_HP();
        playerHPBar.setProgress((double) playerHP / maxPlayerHP);
        enemyHPBar.setProgress((double) enemyHP / maxEnemyHP);

        Text enemyName = new Text(GameLogic.getInstance().getAllPlayer().get(1).getPlayerName());
        enemyName.setFont(Font.font("Verdana", FontWeight.BOLD, 20));
        enemyName.setFill(Color.WHITE);
        enemyName.setEffect(textShadow);

        Text enemyHPText = new Text(enemyHP + " / " + (int)maxEnemyHP);
        enemyHPText.setFont(Font.font("Verdana", FontWeight.BOLD, 14));
        enemyHPText.setFill(Color.WHITE);
        enemyHPText.setEffect(textShadow);

        StackPane enemyHPStack = new StackPane(enemyHPBar, enemyHPText);

        ImageView enemyIcon = new ImageView(enemyImage);
        enemyIcon.setFitHeight(100);
        enemyIcon.setFitWidth(100);
        enemyIcon.setEffect(new DropShadow(10, Color.BLACK));

//        Text enemyCardAmount = new Text(GameLogic.getInstance().getAllPlayerHands().get(1).size() + " Cards in hand");
//        enemyCardAmount.setFont(Font.font("Verdana", FontWeight.NORMAL, 15));
//        enemyCardAmount.setFill(Color.web("#dcdde1"));

        Text playerName = new Text(GameLogic.getInstance().getAllPlayer().get(0).getPlayerName() + "⬇");
        playerName.setFont(Font.font("Verdana", FontWeight.BOLD, 20));
        playerName.setFill(Color.WHITE);
        playerName.setEffect(textShadow);

        Text playerHPText = new Text(playerHP + " / " + (int)maxPlayerHP);
        playerHPText.setFont(Font.font("Verdana", FontWeight.BOLD, 14));
        playerHPText.setFill(Color.WHITE);
        playerHPText.setEffect(textShadow);

        StackPane playerHPStack = new StackPane(playerHPBar, playerHPText);

        ImageView playerIcon = new ImageView(playerImage);
        playerIcon.setFitHeight(100);
        playerIcon.setFitWidth(100);
        playerIcon.setEffect(new DropShadow(10, Color.BLACK));

        Text deckLeft = new Text("Deck has " + GameLogic.getInstance().getDeck().size() + " cards left");
        deckLeft.setFont(Font.font("Verdana", FontPosture.ITALIC, 15));
        deckLeft.setFill(Color.web("#f5f6fa"));

        this.getChildren().addAll(enemyName, enemyHPStack, enemyIcon,
                playerName, playerHPStack, playerIcon, deckLeft);
    }

    public void showResult() {
        Text winner = new Text();
        winner.setFont(Font.font("Verdana", FontWeight.BOLD, 40));
        winner.setEffect(new DropShadow(10, Color.BLACK));

        String result = "";
        int yourHP = GameLogic.getInstance().getAllPlayer().get(0).getHp();
        int enemyHP = GameLogic.getInstance().getAllPlayer().get(1).getHp();
        ImageView loseIcon = new ImageView(loseImage);
        ImageView winIcon = new ImageView(winImage);
        ImageView resultImage = new ImageView(playerImage);

        if (GameLogic.getInstance().getDeck().isEmpty()) {
            if (yourHP < enemyHP) {
                result = GameLogic.getInstance().getAllPlayer().get(0).getPlayerName() + " LOSE";
                winner.setFill(Color.web("#ff4757"));
                resultImage = loseIcon;
            } else if (yourHP > enemyHP) {
                result = GameLogic.getInstance().getAllPlayer().get(0).getPlayerName() + " WIN !!!";
                winner.setFill(Color.web("#2ed573"));
                resultImage = winIcon;
            } else {
                result = "DRAW MATCH";
                winner.setFill(Color.web("#eccc68"));
            }
        } else {
            if (yourHP == 0) {
                result = GameLogic.getInstance().getAllPlayer().get(0).getPlayerName() + " LOSE";
                winner.setFill(Color.web("#ff4757"));
                resultImage = loseIcon;
            } else if (enemyHP == 0) {
                result = GameLogic.getInstance().getAllPlayer().get(0).getPlayerName() + " WIN !!!";
                winner.setFill(Color.web("#2ed573"));
                resultImage = winIcon;
            }
        }

        if (!result.isEmpty()) {
            this.getChildren().clear();
            winner.setText(result);
            resultImage.setFitHeight(150);
            resultImage.setFitWidth(150);
            resultImage.setEffect(new DropShadow(20, Color.BLACK));
            this.getChildren().addAll(resultImage, winner);
        }
    }
}