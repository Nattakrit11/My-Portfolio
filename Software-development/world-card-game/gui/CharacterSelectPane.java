package gui;

import javafx.geometry.Insets;
import javafx.geometry.Pos;
import javafx.scene.control.Button;
import javafx.scene.control.Label;
import javafx.scene.control.ScrollPane;
import javafx.scene.image.Image;
import javafx.scene.image.ImageView;
import javafx.scene.layout.*;
import javafx.scene.paint.Color;
import javafx.scene.effect.DropShadow;

public class CharacterSelectPane extends StackPane {

    private final String[] iconNames = {
            "icon_unite01_1_ichika", "icon_unite01_2_saki", "icon_unite01_3_honami", "icon_unite01_4_shiho", "icon_unite01_5_miku", "icon_unite01_6_luka",
            "icon_unite02_1_minori", "icon_unite02_2_haruka", "icon_unite02_3_airi", "icon_unite02_4_shizuku", "icon_unite02_5_miku", "icon_unite02_6_rin",
            "icon_unite03_1_kohane", "icon_unite03_2_an", "icon_unite03_3_akito", "icon_unite03_4_toya", "icon_unite03_5_miku", "icon_unite03_6_len", "icon_unite03_7_meiko",
            "icon_unite04_1_tsukasa", "icon_unite04_2_emu", "icon_unite04_3_nene", "icon_unite04_4_rui", "icon_unite04_5_miku", "icon_unite04_6_kaito",
            "icon_unite05_1_kanade", "icon_unite05_2_mafuyu", "icon_unite05_3_ena", "icon_unite05_4_mizuki", "icon_unite05_5_miku",
            "icon_virtualsinger_1_miku", "icon_virtualsinger_2_rin", "icon_virtualsinger_3_len", "icon_virtualsinger_4_meiko", "icon_virtualsinger_5_luka", "icon_virtualsinger_6_kaito"
    };

    public CharacterSelectPane(Runnable onNextClick, Runnable onBackClick) {
        Image bgImg = new Image(ClassLoader.getSystemResource("picture/pjsk_bg/bg_virtualsinger.png").toString());
        setBackground(new Background(new BackgroundImage(bgImg, null, null, null, new BackgroundSize(1.0, 1.0, true, true, false, false))));

        VBox mainContent = new VBox(20);
        mainContent.setAlignment(Pos.CENTER);
        mainContent.setPadding(new Insets(30, 0, 30, 0));

        Label title = new Label("SELECT YOUR CHARACTER");
        title.setStyle("-fx-text-fill: #2c3e50; -fx-font-size: 50px; -fx-font-weight: bold; -fx-effect: dropshadow(gaussian, white, 10, 0.8, 0, 0);");

        TilePane tilePane = new TilePane();
        tilePane.setAlignment(Pos.CENTER);
        tilePane.setHgap(20);
        tilePane.setVgap(20);
        tilePane.setPrefColumns(6);
        tilePane.setMaxWidth(1000);

        for (String iconName : iconNames) {
            try {
                String path = "picture/pjsk_icon/" + iconName + ".png";
                Image charImg = new Image(ClassLoader.getSystemResource(path).toString());
                ImageView iv = new ImageView(charImg);
                setupCharacterIcon(iv, charImg, onNextClick);
                tilePane.getChildren().add(iv);
            } catch (Exception e) {
                System.out.println("not found" + iconName + ".png");
            }
        }

        ScrollPane scrollPane = new ScrollPane(tilePane);
        scrollPane.setFitToWidth(true);
        scrollPane.setStyle("-fx-background-color: transparent; -fx-background: transparent;");
        VBox.setVgrow(scrollPane, Priority.ALWAYS);

        mainContent.getChildren().addAll(title, scrollPane);

        Button backBtn = new Button("⬅ BACK");
        backBtn.setStyle("-fx-background-color: #ff4757; -fx-text-fill: white; -fx-font-size: 18px; -fx-font-weight: bold; -fx-background-radius: 20; -fx-cursor: hand; -fx-effect: dropshadow(three-pass-box, rgba(0,0,0,0.4), 5, 0, 0, 2);");
        backBtn.setOnMouseEntered(e -> { backBtn.setScaleX(1.1); backBtn.setScaleY(1.1); });
        backBtn.setOnMouseExited(e -> { backBtn.setScaleX(1.0); backBtn.setScaleY(1.0); });
        backBtn.setOnMouseClicked(e -> onBackClick.run());
        StackPane.setAlignment(backBtn, Pos.TOP_LEFT);
        StackPane.setMargin(backBtn, new Insets(20));


        this.getChildren().addAll(mainContent, backBtn);
    }

    private void setupCharacterIcon(ImageView iv, Image img, Runnable onNextClick) {
        iv.setFitWidth(130);
        iv.setFitHeight(130);
        iv.setStyle("-fx-cursor: hand;");
        iv.setEffect(new DropShadow(15, Color.rgb(0,0,0,0.3)));
        iv.setPickOnBounds(true);

        iv.setOnMouseEntered(e -> { iv.setScaleX(1.15); iv.setScaleY(1.15); });
        iv.setOnMouseExited(e -> { iv.setScaleX(1.0); iv.setScaleY(1.0); });

        iv.setOnMouseClicked(e -> {
            GameConfig.playerIcon = img;
            onNextClick.run();
        });
    }
}