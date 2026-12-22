import java.io.IOException;
import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.io.DoubleWritable;
import org.apache.hadoop.io.LongWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Job;
import org.apache.hadoop.mapreduce.Mapper;
import org.apache.hadoop.mapreduce.Reducer;
import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;
import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;

/**
 * Praktikum minggu 3-4: rata-rata harga per komoditas per bulan.
 * Masukan : harga_long.csv (tanggal,komoditas,harga_rp). Baris judul dan harga kosong dilewati.
 * Keluaran: komoditas|YYYY-MM  <TAB>  rata-rata harga (Rp/kg, 2 desimal).
 */
public class AvgHargaBulanan {

    /** Pencacah bawaan Hadoop untuk melihat kualitas data di log job. */
    public enum Kualitas { BARIS_VALID, BARIS_KOSONG, BARIS_RUSAK }

    /** Mapper: (komoditas|YYYY-MM, harga). */
    public static class PemetaHarga extends Mapper<LongWritable, Text, Text, DoubleWritable> {
        private final Text kunci = new Text();
        private final DoubleWritable harga = new DoubleWritable();

        @Override
        protected void map(LongWritable offset, Text baris, Context ctx) throws IOException, InterruptedException {
            String s = baris.toString();
            if (s.startsWith("tanggal,")) return;                // baris judul
            String[] f = s.split(",", -1);
            if (f.length < 3) { ctx.getCounter(Kualitas.BARIS_RUSAK).increment(1); return; }
            if (f[2].trim().isEmpty() || f[2].trim().equals("-")) {   // tidak ada harga: dilewati, tanpa interpolasi
                ctx.getCounter(Kualitas.BARIS_KOSONG).increment(1);
                return;
            }
            try {
                harga.set(Double.parseDouble(f[2].trim()));
            } catch (NumberFormatException e) {
                ctx.getCounter(Kualitas.BARIS_RUSAK).increment(1);
                return;
            }
            kunci.set(f[1] + "|" + f[0].substring(0, 7));
            ctx.getCounter(Kualitas.BARIS_VALID).increment(1);
            ctx.write(kunci, harga);
        }
    }

    /** Reducer: rata-rata semua harga satu kunci. (Tidak dipakai sebagai combiner: rata-rata tidak asosiatif.) */
    public static class RataRataHarga extends Reducer<Text, DoubleWritable, Text, Text> {
        @Override
        protected void reduce(Text kunci, Iterable<DoubleWritable> nilai, Context ctx) throws IOException, InterruptedException {
            double jumlah = 0; long n = 0;
            for (DoubleWritable v : nilai) { jumlah += v.get(); n++; }
            ctx.write(kunci, new Text(String.format(java.util.Locale.US, "%.2f", jumlah / n)));
        }
    }

    /** Driver. Pakai: hadoop jar cangkira-mr.jar AvgHargaBulanan <masukan> <keluaran> */
    public static void main(String[] args) throws Exception {
        if (args.length != 2) {
            System.err.println("Pakai: AvgHargaBulanan <masukan> <keluaran>");
            System.exit(2);
        }
        Job job = Job.getInstance(new Configuration(), "rata-rata harga bulanan cangkira");
        job.setJarByClass(AvgHargaBulanan.class);
        job.setMapperClass(PemetaHarga.class);
        job.setReducerClass(RataRataHarga.class);
        job.setMapOutputKeyClass(Text.class);
        job.setMapOutputValueClass(DoubleWritable.class);
        job.setOutputKeyClass(Text.class);
        job.setOutputValueClass(Text.class);
        FileInputFormat.addInputPath(job, new Path(args[0]));
        FileOutputFormat.setOutputPath(job, new Path(args[1]));
        System.exit(job.waitForCompletion(true) ? 0 : 1);
    }
}
