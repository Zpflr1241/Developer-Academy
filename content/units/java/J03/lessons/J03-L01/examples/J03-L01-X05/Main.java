public class Main {
    public static void main(String[] args) {
        int level = 3;
        String name = switch (level) {
            case 1 -> "하";
            case 2 -> "중";
        };
        System.out.println(name);
    }
}
