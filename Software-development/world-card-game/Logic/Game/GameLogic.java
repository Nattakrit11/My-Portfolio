package Logic.Game;


import Logic.Card.*;
import Logic.Player.Player;
import gui.RootPane;
import javafx.application.Platform;
import javafx.scene.media.AudioClip;

import java.util.ArrayList;
import java.util.Collections;

public class GameLogic {
    private final int initialPlayerCount = 2;
    private final ArrayList<BaseCard> deck;
    private final ArrayList<ArrayList<BaseCard>> playerHands;
    private int currentPlayer;
    private BaseCard topCard;
    private ArrayList<CardColor> allColor;
    private ArrayList<CardSymbol> allSymbol;
    private ArrayList<Player> allPlayer;
    private boolean isPlayed;
    private static GameLogic instance = null;
//    private BackGroundMusicWrapper backGroundMusicWrapper;

    private GameLogic() {
        //set song
//        backGroundMusicWrapper = new BackGroundMusicWrapper(new AudioClip(ClassLoader.getSystemResource("audio/final_bgm.WAV").toString()));
        //set Red Blue Yellow
        allColor = new ArrayList<>();
        allColor.add(CardColor.RED);
        allColor.add(CardColor.CYAN);
        allColor.add(CardColor.YELLOW);
        //set all symbol
        allSymbol = new ArrayList<>();
        allSymbol.add(CardSymbol.ATTACK);
        allSymbol.add(CardSymbol.HEALING);
        allSymbol.add(CardSymbol.SPECIAL);
        //set all player
        allPlayer = new ArrayList<>();
        allPlayer.add(new Player("You"));
        allPlayer.add(new Player("Enemy"));

        deck = new ArrayList<>();
        playerHands = new ArrayList<>();
        for (int i = 0; i < initialPlayerCount; i++) {
            ArrayList<BaseCard> hand = new ArrayList<>();
            playerHands.add(hand);
        }
        currentPlayer = 0;

    }

    public static GameLogic getInstance() {
        if (instance == null) {
            instance = new GameLogic();
        }
        return instance;
    }

    public static void clearInstance() {
        instance = null;
    }

    public void initGame() {
        // Create the full deck of 30 cards
        for (int i = 0; i < 3; i++) {
            // Special Card x4 for each color
            for (int j = 0; j < 4; j++) {
                getDeck().add(new SpecialCard(allColor.get(i)));
            }
            // Heal Card x2 for each color
            for (int j = 0; j < 2; j++) {
                getDeck().add(new HealCard(allColor.get(i)));
            }
            // Attack Card x4 for each color
            for (int j = 0; j < 4; j++) {
                getDeck().add(new AttackCard(allColor.get(i)));
            }
        }
        // Shuffle and hand out 3 cards to each player
        Collections.shuffle(deck);
        for (int i = 0; i < initialPlayerCount * 2; i++) {
            BaseCard card = deck.remove(0);
            playerHands.get(i % initialPlayerCount).add(card);
        }
        // Set the top card
        topCard = deck.remove(0);
    }

    public void draw(int amount) {
        int todraw = amount;
        if (amount > getDeck().size()) {
            todraw = getDeck().size();
        }
        for (int i = 0; i < todraw; i++) {
            GameLogic.getInstance().getCurrentPlayerHand().add(getDeck().get(0));
            getDeck().remove(0);
        }
    }

    public boolean isGameOver() {
        return getDeck().isEmpty() || getAllPlayer().get(0).getHp() == 0 || getAllPlayer().get(1).getHp() == 0;
    }

    public static void newGame() {
        Thread thread = new Thread() {
            @Override
            public void run() {
                clearInstance();
                GameLogic gameInstance = GameLogic.getInstance();
                gameInstance.initGame();

//                GameLogic.getInstance().getBackGroundMusicWrapper().interrupt();
//                GameLogic.getInstance().getBackGroundMusicWrapper().start();
                Platform.runLater(new Runnable() {
                    @Override
                    public void run() {
                        RootPane.getCardField().updateTopCard();
                        RootPane.getHealthPointPane().updateHP(GameLogic.getInstance().getAllPlayer().get(0).getMAX_HP(), GameLogic.getInstance().getAllPlayer().get(1).getMAX_HP());
                    }
                });

                while (!gameInstance.isGameOver()) {
                    int currentPlayer = gameInstance.getCurrentPlayer();
                    GameLogic.getInstance().draw(1);
                    ArrayList<BaseCard> enemyHand = gameInstance.getPlayerHand(1);
                    ArrayList<BaseCard> playerHand = gameInstance.getPlayerHand(0);

                    //need to update player hand
                    if (currentPlayer == 0) {
                        GameLogic.getInstance().setPlayed(false);
                        Platform.runLater(new Runnable() {
                            @Override
                            public void run() {
                                //updatecard
                                RootPane.getPlayerHandPane().updatePlayerHand();
                            }
                        });
                    } else {
                        Platform.runLater(new Runnable() {
                            @Override
                            public void run() {
                                //Update amount of enemy hand
                                RootPane.getHealthPointPane().updateHP(GameLogic.getInstance().getAllPlayer().get(0).getHp(), GameLogic.getInstance().getAllPlayer().get(1).getHp());
                            }
                        });
                    }

                    // --- GAME STEP 2. Choose a card to be played ---
                    if (currentPlayer == 0) {
                        while (!gameInstance.getPlayed()) {
                            System.out.print("");
                        }
                    } else {
                        BaseCard Card = enemyHand.get(0);
                        GameLogic.getInstance().getCurrentPlayerHand().remove(0);
                        Card.performEffect();
                        GameLogic.getInstance().setTopCard(Card);

                        Platform.runLater(new Runnable() {
                            @Override
                            public void run() {
                                //update amount of enemy card and update new topcard
                                RootPane.getCardField().updateTopCard();
                                RootPane.getHealthPointPane().updateHP(GameLogic.getInstance().getAllPlayer().get(0).getHp(), GameLogic.getInstance().getAllPlayer().get(1).getHp());
                            }
                        });
                    }
                    Platform.runLater(new Runnable() {
                        @Override
                        public void run() {
                            //update hp of both player
                            RootPane.getHealthPointPane().updateHP(GameLogic.getInstance().getAllPlayer().get(0).getHp(), GameLogic.getInstance().getAllPlayer().get(1).getHp());
                        }
                    });
                    gameInstance.goToNextPlayer();
                }
                Platform.runLater(new Runnable() {
                    @Override
                    public void run() {
                        RootPane.getHealthPointPane().showResult();
                        RootPane.getPlayerHandPane().setToRestart();
                    }
                });
            }
        };
        thread.start();
    }

    public ArrayList<BaseCard> getDeck() {
        return deck;
    }

    public ArrayList<BaseCard> getPlayerHand(int playerIndex) {
        return playerHands.get(playerIndex);
    }

    public ArrayList<ArrayList<BaseCard>> getAllPlayerHands() {
        return playerHands;
    }

    public int getCurrentPlayer() {
        return currentPlayer;
    }

    public ArrayList<BaseCard> getCurrentPlayerHand() {
        return playerHands.get(currentPlayer);
    }

    public void goToNextPlayer() {
        currentPlayer = Math.floorMod(currentPlayer + 1, initialPlayerCount);
    }

    public int getInitialPlayerCount() {
        return initialPlayerCount;
    }

    public BaseCard getTopCard() {
        return topCard;
    }

    public void setTopCard(BaseCard topCard) {
        this.topCard = topCard;
    }

    public ArrayList<Player> getAllPlayer() {
        return allPlayer;
    }

    public boolean getPlayed() {
        return this.isPlayed;
    }

    public void setPlayed(boolean played) {
        isPlayed = played;
    }

//    public BackGroundMusicWrapper getBackGroundMusicWrapper() {
//        return backGroundMusicWrapper;
//    }
}
