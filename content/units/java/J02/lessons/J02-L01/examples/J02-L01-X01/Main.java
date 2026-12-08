public class Main {
    public static void main(String[] args) {
        // 정수형: 크기(비트)와 표현 범위는 상수로 관찰한다
        System.out.println("byte  " + Byte.SIZE + " " + Byte.MIN_VALUE + " ~ " + Byte.MAX_VALUE);
        System.out.println("short " + Short.SIZE + " " + Short.MIN_VALUE + " ~ " + Short.MAX_VALUE);
        System.out.println("int   " + Integer.SIZE + " " + Integer.MIN_VALUE + " ~ " + Integer.MAX_VALUE);
        System.out.println("long  " + Long.SIZE + " " + Long.MIN_VALUE + " ~ " + Long.MAX_VALUE);

        // char는 부호 없는 16비트 정수이다
        System.out.println("char  " + Character.SIZE + " " + (int) Character.MIN_VALUE + " ~ " + (int) Character.MAX_VALUE);

        // 실수형: 크기와 가장 큰 유한값
        System.out.println("float  " + Float.SIZE + " " + Float.MAX_VALUE);
        System.out.println("double " + Double.SIZE + " " + Double.MAX_VALUE);
    }
}
