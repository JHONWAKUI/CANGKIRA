import java.io.IOException;
import java.util.StringTokenizer;
import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.io.IntWritable;
import org.apache.hadoop.io.LongWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Job;
import org.apache.hadoop.mapreduce.Mapper;
import org.apache.hadoop.mapreduce.Reducer;
import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;
import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;

/** Praktikum minggu 3: Word Count. Menghitung kemunculan tiap kata pada teks masukan. */
public class WordCount {

    /** Mapper: tiap kata menjadi pasangan (kata, 1). */
    public static class PemetaKata extends Mapper<LongWritable, Text, Text, IntWritable> {
        private static final IntWritable SATU = new IntWritable(1);
        private final Text kata = new Text();

        @Override
        protected void map(LongWritable offset, Text baris, Context ctx) throws IOException, InterruptedException {
            StringTokenizer st = new StringTokenizer(baris.toString());
            while (st.hasMoreTokens()) {
                kata.set(st.nextToken());
                ctx.write(kata, SATU);
            }
        }
    }

    /** Reducer (juga dipakai sebagai combiner): menjumlahkan semua angka 1 milik satu kata. */
    public static class PenjumlahKata extends Reducer<Text, IntWritable, Text, IntWritable> {
        private final IntWritable hasil = new IntWritable();

        @Override
        protected void reduce(Text kata, Iterable<IntWritable> nilai, Context ctx) throws IOException, InterruptedException {
            int jumlah = 0;
            for (IntWritable v : nilai) jumlah += v.get();
            hasil.set(jumlah);
            ctx.write(kata, hasil);
        }
    }

    /** Driver: konfigurasi job. Pakai: hadoop jar cangkira-mr.jar WordCount <masukan> <keluaran> */
    public static void main(String[] args) throws Exception {
        if (args.length != 2) {
            System.err.println("Pakai: WordCount <masukan> <keluaran>");
            System.exit(2);
        }
        Job job = Job.getInstance(new Configuration(), "word count cangkira");
        job.setJarByClass(WordCount.class);
        job.setMapperClass(PemetaKata.class);
        job.setCombinerClass(PenjumlahKata.class);
        job.setReducerClass(PenjumlahKata.class);
        job.setOutputKeyClass(Text.class);
        job.setOutputValueClass(IntWritable.class);
        FileInputFormat.addInputPath(job, new Path(args[0]));
        FileOutputFormat.setOutputPath(job, new Path(args[1]));
        System.exit(job.waitForCompletion(true) ? 0 : 1);
    }
}
