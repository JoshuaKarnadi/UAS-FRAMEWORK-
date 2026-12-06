--
-- PostgreSQL database dump
--

\restrict tpN6j9tjlQdApFJNVraTNzhHlFwyVdjQy8C8yjNMvL6ApstnYxwSEFE94ZCuWkm

-- Dumped from database version 18.6
-- Dumped by pg_dump version 18.6

-- Started on 2026-12-07 02:39:40

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- TOC entry 228 (class 1259 OID 16892)
-- Name: order_items; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.order_items (
    id integer NOT NULL,
    order_id integer NOT NULL,
    product_id integer,
    nama_produk character varying(150) NOT NULL,
    harga_gbp double precision NOT NULL,
    quantity integer NOT NULL
);


ALTER TABLE public.order_items OWNER TO postgres;

--
-- TOC entry 227 (class 1259 OID 16891)
-- Name: order_items_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.order_items_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.order_items_id_seq OWNER TO postgres;

--
-- TOC entry 5062 (class 0 OID 0)
-- Dependencies: 227
-- Name: order_items_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.order_items_id_seq OWNED BY public.order_items.id;


--
-- TOC entry 224 (class 1259 OID 16847)
-- Name: orders; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.orders (
    id integer NOT NULL,
    user_id integer NOT NULL,
    total_gbp double precision NOT NULL,
    catatan_hadiah text,
    status character varying(40) NOT NULL,
    created_at timestamp without time zone NOT NULL
);


ALTER TABLE public.orders OWNER TO postgres;

--
-- TOC entry 223 (class 1259 OID 16846)
-- Name: orders_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.orders_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.orders_id_seq OWNER TO postgres;

--
-- TOC entry 5063 (class 0 OID 0)
-- Dependencies: 223
-- Name: orders_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.orders_id_seq OWNED BY public.orders.id;


--
-- TOC entry 222 (class 1259 OID 16830)
-- Name: products; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.products (
    id integer NOT NULL,
    nama_produk character varying(150) NOT NULL,
    kategori character varying(60) NOT NULL,
    deskripsi text NOT NULL,
    harga_gbp double precision NOT NULL,
    stok integer NOT NULL,
    image_url character varying(500),
    created_at timestamp without time zone NOT NULL
);


ALTER TABLE public.products OWNER TO postgres;

--
-- TOC entry 221 (class 1259 OID 16829)
-- Name: products_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.products_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.products_id_seq OWNER TO postgres;

--
-- TOC entry 5064 (class 0 OID 0)
-- Dependencies: 221
-- Name: products_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.products_id_seq OWNED BY public.products.id;


--
-- TOC entry 226 (class 1259 OID 16867)
-- Name: segmentasi_hasil; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.segmentasi_hasil (
    id integer NOT NULL,
    nama_pelanggan character varying(100) NOT NULL,
    sumber_data character varying(30) NOT NULL,
    user_id integer,
    recency integer NOT NULL,
    frequency integer NOT NULL,
    monetary double precision NOT NULL,
    cluster integer NOT NULL,
    segmen character varying(30) NOT NULL,
    strategi text NOT NULL,
    created_at timestamp without time zone NOT NULL
);


ALTER TABLE public.segmentasi_hasil OWNER TO postgres;

--
-- TOC entry 225 (class 1259 OID 16866)
-- Name: segmentasi_hasil_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.segmentasi_hasil_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.segmentasi_hasil_id_seq OWNER TO postgres;

--
-- TOC entry 5065 (class 0 OID 0)
-- Dependencies: 225
-- Name: segmentasi_hasil_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.segmentasi_hasil_id_seq OWNED BY public.segmentasi_hasil.id;


--
-- TOC entry 220 (class 1259 OID 16814)
-- Name: users; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.users (
    id integer NOT NULL,
    nama character varying(100) NOT NULL,
    email character varying(150) NOT NULL,
    password_hash character varying(255) NOT NULL,
    role character varying(20) NOT NULL,
    created_at timestamp without time zone NOT NULL
);


ALTER TABLE public.users OWNER TO postgres;

--
-- TOC entry 219 (class 1259 OID 16813)
-- Name: users_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.users_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.users_id_seq OWNER TO postgres;

--
-- TOC entry 5066 (class 0 OID 0)
-- Dependencies: 219
-- Name: users_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.users_id_seq OWNED BY public.users.id;


--
-- TOC entry 4880 (class 2604 OID 16895)
-- Name: order_items id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.order_items ALTER COLUMN id SET DEFAULT nextval('public.order_items_id_seq'::regclass);


--
-- TOC entry 4878 (class 2604 OID 16850)
-- Name: orders id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.orders ALTER COLUMN id SET DEFAULT nextval('public.orders_id_seq'::regclass);


--
-- TOC entry 4877 (class 2604 OID 16833)
-- Name: products id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.products ALTER COLUMN id SET DEFAULT nextval('public.products_id_seq'::regclass);


--
-- TOC entry 4879 (class 2604 OID 16870)
-- Name: segmentasi_hasil id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.segmentasi_hasil ALTER COLUMN id SET DEFAULT nextval('public.segmentasi_hasil_id_seq'::regclass);


--
-- TOC entry 4876 (class 2604 OID 16817)
-- Name: users id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users ALTER COLUMN id SET DEFAULT nextval('public.users_id_seq'::regclass);


--
-- TOC entry 5056 (class 0 OID 16892)
-- Dependencies: 228
-- Data for Name: order_items; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.order_items (id, order_id, product_id, nama_produk, harga_gbp, quantity) FROM stdin;
1	1	9	Classic English Christmas Hamper	59	1
2	1	4	Earl Grey & Winter Spice Tea Tin	7.5	2
3	2	6	Lambswool Tartan Scarf	24	1
4	2	8	Pine & Cinnamon Scented Candle	11	2
5	3	2	Mince Pies Gift Box (12 pcs)	9.95	3
6	3	3	Scottish Shortbread Tartan Tin	8.95	2
7	4	7	Wooden Nutcracker Soldier Figurine	19.5	1
8	4	10	Robin Redbreast Ornament Set (3 pcs)	13.25	1
9	5	5	Luxury Christmas Crackers (Set of 6)	12	1
\.


--
-- TOC entry 5052 (class 0 OID 16847)
-- Dependencies: 224
-- Data for Name: orders; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.orders (id, user_id, total_gbp, catatan_hadiah, status, created_at) FROM stdin;
1	2	74	Selamat Natal untuk keluarga di rumah!	Menunggu Konfirmasi	2026-12-04 16:56:51.368097
2	2	46	Merry Christmas, semoga hangat selalu.	Selesai	2026-11-01 16:56:51.368353
3	2	47.75	\N	Selesai	2026-09-07 16:56:51.368472
4	3	32.75	Untuk dekorasi pohon Natal.	Dikirim	2026-11-16 16:56:51.369135
5	3	12	\N	Selesai	2026-07-09 16:56:51.369269
\.


--
-- TOC entry 5050 (class 0 OID 16830)
-- Dependencies: 222
-- Data for Name: products; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.products (id, nama_produk, kategori, deskripsi, harga_gbp, stok, image_url, created_at) FROM stdin;
1	Traditional Christmas Pudding 454g	Makanan & Manisan	Puding Natal klasik berisi buah kering, rempah, dan sedikit brandy, dikukus perlahan sesuai resep tradisional Inggris. Sajikan hangat dengan brandy butter.	14.5	40	/static/img/products/christmas-pudding.svg	2026-12-06 16:56:51.361852
2	Mince Pies Gift Box (12 pcs)	Makanan & Manisan	Dua belas mince pie berkulit mentega renyah dengan isian buah dan rempah. Camilan wajib di meja Natal Inggris.	9.95	60	/static/img/products/mince-pies.svg	2026-12-06 16:56:51.361857
3	Scottish Shortbread Tartan Tin	Makanan & Manisan	Kue shortbread mentega dalam kaleng motif tartan merah. Kalengnya cantik untuk disimpan lagi setelah isinya habis.	8.95	55	/static/img/products/shortbread-tin.svg	2026-12-06 16:56:51.361858
4	Earl Grey & Winter Spice Tea Tin	Minuman	Teh Earl Grey beraroma jeruk bergamot dengan kayu manis dan cengkih. Isi 40 kantong teh dalam kaleng bergaya klasik.	7.5	70	/static/img/products/tea-tin.svg	2026-12-06 16:56:51.36187
5	Luxury Christmas Crackers (Set of 6)	Dekorasi & Pesta	Enam cracker Natal berisi mahkota kertas, lelucon, dan hadiah kecil. Tradisi meja makan Natal ala Inggris.	12	45	/static/img/products/christmas-crackers.svg	2026-12-06 16:56:51.361871
6	Lambswool Tartan Scarf	Fashion	Syal wol domba lembut bermotif tartan merah-hijau, hangat untuk musim dingin. Ukuran 180 x 30 cm.	24	25	/static/img/products/tartan-scarf.svg	2026-12-06 16:56:51.361872
7	Wooden Nutcracker Soldier Figurine	Dekorasi & Pesta	Patung prajurit pemecah kacang dari kayu, tinggi 30 cm, dicat tangan. Pajangan Natal klasik untuk rak atau meja.	19.5	18	/static/img/products/nutcracker.svg	2026-12-06 16:56:51.361872
8	Pine & Cinnamon Scented Candle	Dekorasi & Pesta	Lilin aromaterapi beraroma pinus dan kayu manis dalam gelas bening bertutup emas. Menyala sekitar 45 jam.	11	35	/static/img/products/scented-candle.svg	2026-12-06 16:56:51.361873
9	Classic English Christmas Hamper	Hamper	Keranjang hamper berisi puding Natal, mince pies, shortbread, teh, dan cokelat. Pilihan lengkap untuk hadiah keluarga atau kolega.	59	12	/static/img/products/christmas-hamper.svg	2026-12-06 16:56:51.361874
10	Robin Redbreast Ornament Set (3 pcs)	Dekorasi & Pesta	Tiga ornamen burung robin dari kaca tiup dengan finishing glitter emas. Robin adalah ikon kartu Natal Inggris.	13.25	4	/static/img/products/robin-ornaments.svg	2026-12-06 16:56:51.361875
\.


--
-- TOC entry 5054 (class 0 OID 16867)
-- Dependencies: 226
-- Data for Name: segmentasi_hasil; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.segmentasi_hasil (id, nama_pelanggan, sumber_data, user_id, recency, frequency, monetary, cluster, segmen, strategi, created_at) FROM stdin;
\.


--
-- TOC entry 5048 (class 0 OID 16814)
-- Dependencies: 220
-- Data for Name: users; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.users (id, nama, email, password_hash, role, created_at) FROM stdin;
1	Admin Albion Noel	admin@albionnoel.com	$pbkdf2-sha256$29000$MKY0xjinFIKQUso55xyjtA$Oeqdr.EKjILUN0jZ6xa661D4FbC7BAqnbd7VRAC.qB0	admin	2026-12-06 16:56:51.352587
2	Joshua Yovany Karnadi	joshua@example.com	$pbkdf2-sha256$29000$ay1lTAkBoDSm9F6LcQ5hrA$m41ZNNz51meYHRFDGwovhdLAOSEKMmFl2LmUAu2WDRw	customer	2026-12-06 16:56:51.352592
3	Jovan Sebastian	jovan@example.com	$pbkdf2-sha256$29000$IQRgzNkbo9Q6Z6z1PsdYSw$469zXAMTbeq8WrBBlSg2kSR/tq44bofDa.P0ToOuAeg	customer	2026-12-06 16:56:51.352594
\.


--
-- TOC entry 5067 (class 0 OID 0)
-- Dependencies: 227
-- Name: order_items_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.order_items_id_seq', 9, true);


--
-- TOC entry 5068 (class 0 OID 0)
-- Dependencies: 223
-- Name: orders_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.orders_id_seq', 5, true);


--
-- TOC entry 5069 (class 0 OID 0)
-- Dependencies: 221
-- Name: products_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.products_id_seq', 10, true);


--
-- TOC entry 5070 (class 0 OID 0)
-- Dependencies: 225
-- Name: segmentasi_hasil_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.segmentasi_hasil_id_seq', 1, false);


--
-- TOC entry 5071 (class 0 OID 0)
-- Dependencies: 219
-- Name: users_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.users_id_seq', 3, true);


--
-- TOC entry 4895 (class 2606 OID 16902)
-- Name: order_items order_items_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.order_items
    ADD CONSTRAINT order_items_pkey PRIMARY KEY (id);


--
-- TOC entry 4889 (class 2606 OID 16859)
-- Name: orders orders_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.orders
    ADD CONSTRAINT orders_pkey PRIMARY KEY (id);


--
-- TOC entry 4886 (class 2606 OID 16844)
-- Name: products products_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.products
    ADD CONSTRAINT products_pkey PRIMARY KEY (id);


--
-- TOC entry 4892 (class 2606 OID 16884)
-- Name: segmentasi_hasil segmentasi_hasil_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.segmentasi_hasil
    ADD CONSTRAINT segmentasi_hasil_pkey PRIMARY KEY (id);


--
-- TOC entry 4883 (class 2606 OID 16827)
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (id);


--
-- TOC entry 4893 (class 1259 OID 16913)
-- Name: ix_order_items_order_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_order_items_order_id ON public.order_items USING btree (order_id);


--
-- TOC entry 4887 (class 1259 OID 16865)
-- Name: ix_orders_user_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_orders_user_id ON public.orders USING btree (user_id);


--
-- TOC entry 4884 (class 1259 OID 16845)
-- Name: ix_products_kategori; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_products_kategori ON public.products USING btree (kategori);


--
-- TOC entry 4890 (class 1259 OID 16890)
-- Name: ix_segmentasi_hasil_segmen; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_segmentasi_hasil_segmen ON public.segmentasi_hasil USING btree (segmen);


--
-- TOC entry 4881 (class 1259 OID 16828)
-- Name: ix_users_email; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX ix_users_email ON public.users USING btree (email);


--
-- TOC entry 4898 (class 2606 OID 16903)
-- Name: order_items order_items_order_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.order_items
    ADD CONSTRAINT order_items_order_id_fkey FOREIGN KEY (order_id) REFERENCES public.orders(id) ON DELETE CASCADE;


--
-- TOC entry 4899 (class 2606 OID 16908)
-- Name: order_items order_items_product_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.order_items
    ADD CONSTRAINT order_items_product_id_fkey FOREIGN KEY (product_id) REFERENCES public.products(id) ON DELETE SET NULL;


--
-- TOC entry 4896 (class 2606 OID 16860)
-- Name: orders orders_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.orders
    ADD CONSTRAINT orders_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- TOC entry 4897 (class 2606 OID 16885)
-- Name: segmentasi_hasil segmentasi_hasil_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.segmentasi_hasil
    ADD CONSTRAINT segmentasi_hasil_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE SET NULL;


-- Completed on 2026-12-07 02:39:40

--
-- PostgreSQL database dump complete
--

\unrestrict tpN6j9tjlQdApFJNVraTNzhHlFwyVdjQy8C8yjNMvL6ApstnYxwSEFE94ZCuWkm

