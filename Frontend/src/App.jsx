import { useState, useRef, React } from "react";
import reactLogo from "./assets/react.svg";
import viteLogo from "/vite.svg";
import { BrowserRouter, Routes, Route, Link } from "react-router-dom";

import Qna from "./components/qna";
import "./App.css";
import axios from "axios";

function App() {
  const [jwt, setjwt] = useState(false);
  const [cardData, setcardData] = useState(null);
  const Name = useRef(null);
  const Password = useRef(null);
  const [lang,setlang]=useState('ja');

  const [summaryData, setsummaryData] = useState(null);

  const sendData = async () => {
    const name_temp = Name.current.value;
    const pass_temp = Password.current.value;
    const target=lang;
    const dict_ = { name: name_temp, password: pass_temp,target:target };
    try {
      console.log('Hii1')
      const response = await axios.post(
        "http://127.0.0.1:8000/card_data",
        dict_
      );
      console.log('Hii2')
      const res_summary = await axios.post(
        "http://127.0.0.1:8000/summary_data",
        dict_
      );

      localStorage.setItem('user_name',name_temp)
      localStorage.setItem('user_password',pass_temp)

      
      setsummaryData(res_summary.data);
      setcardData(response.data);
      console.log("Hii here.")
      console.log(response.data);
      console.log(res_summary.data); // summary data is a list of dicts
    } catch (error) {
      console.log(error);
    }
    setjwt(true);
  };

  // Home Component
  const Home = () => (
    <div className="content">
      <div className="cards-section">
        {cardData.map((item, index) => (
          <div key={index}>
            <div className="main_tag">
              <h2>{item.tag}</h2>
            </div>
            {(() => {
              let cards = [];
              let i = 0;
              console.log(item.img_links);
              while (i < item.img_links.length) {
                cards.push(
                  <div className="card" key={i}>
                    <div className="image">
                      <img src={item.img_links[i]} alt="imge" />
                    </div>
                    <div className="data">
                      <div className="tag">{item.card_tag_text[i]}</div>
                      <div className="headline">
                        {item.cardHeadLineText[i]}
                      </div>
                      <div className="textline">
                        {item.cardSubheadText[i]}
                      </div>
                      <div className="timestamp">
                        {item.timeStamptext[i]}
                      </div>
                    </div>
                  </div>
                );
                i++;
              }
              return cards;
            })()}
          </div>
        ))}
      </div>

      <div className="side-content">
        <div className="side-content-placeholder">
          <h2>Business Highlights</h2>
          {summaryData.map((item, index) => (
            <div key={index}>
              <div className="main_tag">
                <h2>{item.tag}</h2>
              </div>
              {(() => {
                let cards = [];
                let i = 0;

                while (i < item.summary_list.length) {
                  cards.push(
                    <div key={i} className="summary_container">
                      {item.summary_list[i]}
                    </div>
                  );
                  i++;
                }
                return cards;
              })()}
            </div>
          ))}
        </div>
      </div>
    </div>
  );

  return (
    <>
      <div className="body_content">
        <div className="login" style={{ display: jwt ? "none" : "flex" }}>
          <div className="login-box">
            <h2>Welcome Back</h2>
            <input type="text" placeholder="Enter Name" ref={Name} />
            <input
              type="password"
              placeholder="Enter Password"
              ref={Password}
            />
            <button onClick={sendData}>Login</button>
          </div>
        </div>

        {jwt ? (
          <>
            <div className="navbar">
              {/* Header */}
              <div className="title">
                <h3>Tonichi Nexta Meishi</h3>
              </div>
              {/* Options */}
              <div className="page_buttons">
                <button>
                  <Link to="/home" style={{ textDecoration: "None" }}>
                    Home
                  </Link>
                </button>
                <button>
                  <Link to="/Sales_Negotiations">Sales Negotiations</Link>
                </button>
                <button>
                  <Link to="/QnA">QnA</Link>
                </button>
                
                  <button className="lang"  onClick={(e)=>setlang(e.target.value)}>Eng</button>
                  <button className="lang" onClick={(e)=>setlang(e.target.value)}>Jap</button>
                
              </div>
            </div>

            <Routes>
              <Route path="/home" element={<Home />} />
              {/* <Route path="/Sales_Negotiations" element={<div>Sales Negotiations Page</div>} /> */}
              <Route path="/QnA" element={<Qna />} />
              <Route path="/" element={<Home />} />
            </Routes>
          </>
        ) : null}
      </div>
    </>
  );
}

export default App;